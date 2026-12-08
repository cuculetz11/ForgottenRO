/**
 * Simbolizare și clustering pentru layer-ul Locuri_Abandonate.
 * - A7: UniqueValueRenderer pe câmpul `categorie` (simbol distinct per categorie)
 * - A8: featureReduction de tip `cluster`
 */
import UniqueValueRenderer from '@arcgis/core/renderers/UniqueValueRenderer';
import PictureMarkerSymbol from '@arcgis/core/symbols/PictureMarkerSymbol';
import FeatureReductionCluster from '@arcgis/core/layers/support/FeatureReductionCluster';
import LabelClass from '@arcgis/core/layers/support/LabelClass';
import TextSymbol from '@arcgis/core/symbols/TextSymbol';
import PopupTemplate from '@arcgis/core/PopupTemplate';
import AggregateField from '@arcgis/core/layers/support/AggregateField';
import SizeVariable from '@arcgis/core/renderers/visualVariables/SizeVariable';

import { PlaceCategory } from '../../models/place.model';

export const CATEGORY_FIELD = 'categorie';

interface CategoryStyle {
  label: string;
  color: string;
  /** Formă SVG (viewBox 0 0 24 24) – diferită per categorie. */
  shape: string;
  /** Dimensiunea simbolului pe hartă, în pt. */
  size: number;
}

const SHAPES = {
  circle: '<circle cx="12" cy="12" r="9"/>',
  square: '<rect x="4" y="4" width="16" height="16" rx="1.5"/>',
  diamond: '<path d="M12 1.5 22.5 12 12 22.5 1.5 12z"/>',
  triangle: '<path d="M12 2.5 22 20.5H2z"/>',
  /** Cruce plină (sanatoriu / băi). */
  plus: '<path d="M8.5 2h7v6.5H22v7h-6.5V22h-7v-6.5H2v-7h6.5z"/>',
  hexagon: '<path d="M7 2.5h10l5.5 9.5-5.5 9.5H7L1.5 12z"/>',
  /** Casă (sat părăsit). */
  house: '<path d="M12 2 22.5 11H19.5v10.5h-15V11H1.5z"/>',
};

/**
 * Culoare + formă distincte per categorie, ca simbolurile să rămână
 * diferențiabile și pentru utilizatorii cu deficiențe de vedere cromatică.
 */
export const CATEGORY_STYLES: Record<PlaceCategory, CategoryStyle> = {
  fabrica: { label: 'Fabrică / sit industrial', color: '#c2410c', shape: SHAPES.square, size: 13 },
  conac: { label: 'Conac / palat', color: '#7c3aed', shape: SHAPES.diamond, size: 15 },
  cetate: { label: 'Cetate / ruină medievală', color: '#b91c1c', shape: SHAPES.triangle, size: 15 },
  gara: { label: 'Gară / haltă', color: '#1d4ed8', shape: SHAPES.circle, size: 13 },
  sanatoriu: { label: 'Sanatoriu / băi', color: '#0f766e', shape: SHAPES.plus, size: 14 },
  militar: { label: 'Obiectiv militar', color: '#4d7c0f', shape: SHAPES.hexagon, size: 14 },
  sat: { label: 'Sat părăsit', color: '#a16207', shape: SHAPES.house, size: 14 },
  altele: { label: 'Alte locuri', color: '#6b7280', shape: SHAPES.circle, size: 9 },
};

/**
 * Simbol SVG (PictureMarkerSymbol): forma e desenată exact, indiferent de
 * suportul WebGL al browserului (SimpleMarkerSymbol a fost randat ca pătrat în Chrome headless).
 */
function createSymbol({ color, shape, size }: Pick<CategoryStyle, 'color' | 'shape' | 'size'>): PictureMarkerSymbol {
  const svg =
    `<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 24 24">` +
    `<g fill="${color}" stroke="#ffffff" stroke-width="1.6" stroke-linejoin="round">${shape}</g></svg>`;
  return new PictureMarkerSymbol({
    url: `data:image/svg+xml;base64,${btoa(svg)}`,
    width: size,
    height: size,
  });
}

/** A7 – simbol distinct pe fiecare categorie de loc abandonat. */
export function createPlacesRenderer(): UniqueValueRenderer {
  return new UniqueValueRenderer({
    field: CATEGORY_FIELD,
    legendOptions: { title: 'Categorie' },
    uniqueValueInfos: Object.entries(CATEGORY_STYLES).map(([value, cfg]) => ({
      value,
      label: cfg.label,
      symbol: createSymbol(cfg),
    })),
    defaultLabel: 'Necategorizat',
    defaultSymbol: createSymbol(CATEGORY_STYLES.altele),
  });
}

/** Câmp agregat: categoria predominantă (modul) din fiecare cluster. */
const PREDOMINANT_FIELD = 'categorie_predominanta';
/** Prefix pentru valorile renderer-ului care desemnează clustere cu ≥ 2 locuri. */
const GROUP_PREFIX = 'grup_';

/** Arcade: cod categorie -> etichetă lizibilă (pentru popup-ul clusterului). */
const categoryLabelArcade = `Decode($feature.${PREDOMINANT_FIELD}, ${Object.entries(CATEGORY_STYLES)
  .map(([value, cfg]) => `"${value}", "${cfg.label}"`)
  .join(', ')}, "Mixt")`;

/**
 * Renderer pentru clustere: un cluster cu un singur loc păstrează simbolul
 * categoriei (A7); clusterele cu ≥ 2 locuri devin cercuri colorate după
 * categoria predominantă, cu dimensiunea proporțională cu numărul de locuri.
 */
function createClusterRenderer(): UniqueValueRenderer {
  const entries = Object.entries(CATEGORY_STYLES);
  return new UniqueValueRenderer({
    valueExpression: `
      var tip = $feature.${PREDOMINANT_FIELD};
      if ($feature.cluster_count == 1) { return tip; }
      return "${GROUP_PREFIX}" + tip;
    `,
    valueExpressionTitle: 'Categoria predominantă',
    uniqueValueInfos: [
      ...entries.map(([value, cfg]) => ({ value, label: cfg.label, symbol: createSymbol(cfg) })),
      ...entries.map(([value, cfg]) => ({
        value: GROUP_PREFIX + value,
        label: `Grup – ${cfg.label}`,
        symbol: createSymbol({ color: cfg.color, shape: SHAPES.circle, size: 24 }),
      })),
    ],
    defaultSymbol: createSymbol({ color: CATEGORY_STYLES.altele.color, shape: SHAPES.circle, size: 24 }),
    visualVariables: [
      new SizeVariable({
        field: 'cluster_count',
        legendOptions: { title: 'Număr de locuri' },
        stops: [
          { value: 1, size: 14 },
          { value: 2, size: 22 },
          { value: 10, size: 30 },
          { value: 50, size: 42 },
          { value: 100, size: 50 },
        ],
      }),
    ],
  });
}

/**
 * A8 – clustering (featureReduction de tip `cluster`) pe layer-ul de locuri.
 */
export function createPlacesClusterConfig(): FeatureReductionCluster {
  return new FeatureReductionCluster({
    clusterRadius: '80px',
    // La zoom de oraș (~1:50.000) se afișează punctele individuale.
    maxScale: 50000,
    fields: [
      new AggregateField({
        name: PREDOMINANT_FIELD,
        alias: 'Categoria predominantă',
        onStatisticField: CATEGORY_FIELD,
        statisticType: 'mode',
      }),
    ],
    renderer: createClusterRenderer(),
    labelingInfo: [
      new LabelClass({
        where: 'cluster_count > 1',
        deconflictionStrategy: 'none',
        labelPlacement: 'center-center',
        labelExpressionInfo: { expression: "Text($feature.cluster_count, '#,###')" },
        symbol: new TextSymbol({
          color: '#ffffff',
          haloColor: [17, 24, 39, 0.6],
          haloSize: 1,
          font: { family: 'Noto Sans', size: 11, weight: 'bold' },
        }),
      }),
    ],
    popupTemplate: new PopupTemplate({
      title: 'Grup de locuri abandonate',
      content: [
        {
          type: 'text',
          text: 'Acest grup conține <b>{cluster_count}</b> locuri.<br>Categoria predominantă: <b>{expression/categorie-predominanta}</b>.',
        },
      ],
      expressionInfos: [
        {
          name: 'categorie-predominanta',
          title: 'Categoria predominantă',
          expression: categoryLabelArcade,
        },
      ],
      fieldInfos: [{ fieldName: 'cluster_count', format: { places: 0, digitSeparator: true } }],
    }),
  });
}
