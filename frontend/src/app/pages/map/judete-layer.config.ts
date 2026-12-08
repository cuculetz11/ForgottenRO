/**
 * A5 – layer-ul Judete_RO (contururile celor 41 de județe + București).
 * Sursa: Hosted Feature Layer din ArcGIS Online dacă `judeteFeatureLayerUrl`
 * e setat, altfel /data/judete_ro.geojson (generat de gis/fetch_judete.py).
 */
import FeatureLayer from '@arcgis/core/layers/FeatureLayer';
import GeoJSONLayer from '@arcgis/core/layers/GeoJSONLayer';
import SimpleRenderer from '@arcgis/core/renderers/SimpleRenderer';
import SimpleFillSymbol from '@arcgis/core/symbols/SimpleFillSymbol';
import LabelClass from '@arcgis/core/layers/support/LabelClass';
import TextSymbol from '@arcgis/core/symbols/TextSymbol';

export const COUNTY_NAME_FIELD = 'judet';

const LOCAL_GEOJSON_URL = '/data/judete_ro.geojson';

function createCountyRenderer(): SimpleRenderer {
  return new SimpleRenderer({
    symbol: new SimpleFillSymbol({
      color: [0, 0, 0, 0],
      outline: { color: [55, 65, 81, 0.55], width: 1, style: 'dash' },
    }),
  });
}

function createCountyLabels(): LabelClass[] {
  return [
    new LabelClass({
      labelExpressionInfo: { expression: `$feature.${COUNTY_NAME_FIELD}` },
      labelPlacement: 'always-horizontal',
      // Numele județelor la zoom de țară/regiune; dispar la zoom de oraș.
      minScale: 12_000_000,
      maxScale: 600_000,
      symbol: new TextSymbol({
        color: [55, 65, 81, 0.85],
        haloColor: [255, 255, 255, 0.85],
        haloSize: 1.2,
        font: { family: 'Noto Sans', size: 10, weight: 'bold' },
      }),
    }),
  ];
}

export function createCountiesLayer(featureLayerUrl: string): FeatureLayer | GeoJSONLayer {
  const common = {
    title: 'Județe',
    outFields: [COUNTY_NAME_FIELD, 'cod'],
    renderer: createCountyRenderer(),
    labelingInfo: createCountyLabels(),
    // Click-urile pe hartă trebuie să deschidă popup-ul locului, nu al județului.
    popupEnabled: false,
  };
  return featureLayerUrl
    ? new FeatureLayer({ url: featureLayerUrl, ...common })
    : new GeoJSONLayer({ url: LOCAL_GEOJSON_URL, ...common });
}
