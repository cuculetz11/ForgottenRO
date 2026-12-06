import {
  Component,
  ElementRef,
  OnDestroy,
  OnInit,
  signal,
  viewChild,
} from '@angular/core';

import esriConfig from '@arcgis/core/config';
import EsriMap from '@arcgis/core/Map';
import MapView from '@arcgis/core/views/MapView';
import FeatureLayer from '@arcgis/core/layers/FeatureLayer';
import GeoJSONLayer from '@arcgis/core/layers/GeoJSONLayer';
import GraphicsLayer from '@arcgis/core/layers/GraphicsLayer';

import { environment } from '../../../environments/environment';
import { createPlacesClusterConfig, createPlacesRenderer } from './places-layer.config';
import { createCountiesLayer } from './judete-layer.config';

@Component({
  selector: 'app-map',
  standalone: true,
  templateUrl: './map.component.html',
  styleUrl: './map.component.scss',
})
export class MapComponent implements OnInit, OnDestroy {
  private readonly mapViewEl = viewChild.required<ElementRef<HTMLDivElement>>('mapViewNode');

  readonly mapReady = signal(false);
  readonly dataSourceLabel = signal<'ArcGIS FeatureLayer' | 'GeoJSON local'>('GeoJSON local');

  private view?: MapView;
  private map?: EsriMap;
  private placesLayer?: FeatureLayer | GeoJSONLayer;
  private countiesLayer?: FeatureLayer | GeoJSONLayer;
  private readonly routesLayer = new GraphicsLayer({ title: 'Trasee' });

  ngOnInit(): void {
    this.initMap();
  }

  private initMap(): void {
    const hasApiKey =
      !!environment.arcgisApiKey &&
      !environment.arcgisApiKey.startsWith('YOUR_');

    if (hasApiKey) {
      esriConfig.apiKey = environment.arcgisApiKey;
    }

    this.map = new EsriMap({
      basemap: hasApiKey ? 'arcgis/topographic' : 'osm',
    });

    if (environment.locuriFeatureLayerUrl) {
      this.placesLayer = new FeatureLayer({
        url: environment.locuriFeatureLayerUrl,
        title: 'Locuri abandonate din România',
        outFields: ['*'],
      });
      this.dataSourceLabel.set('ArcGIS FeatureLayer');
    } else {
      this.placesLayer = new GeoJSONLayer({
        url: '/data/locuri_initiale.geojson',
        title: 'Locuri abandonate din România',
        outFields: ['*'],
      });
      this.dataSourceLabel.set('GeoJSON local');
    }

    // A7 + A8: simbolizare pe categorii și clustering (pe ambele surse de date)
    this.placesLayer.renderer = createPlacesRenderer();
    this.placesLayer.featureReduction = createPlacesClusterConfig();

    // A5: contururile județelor, sub locuri și trasee
    this.countiesLayer = createCountiesLayer(environment.judeteFeatureLayerUrl);

    this.map.addMany([this.countiesLayer, this.placesLayer, this.routesLayer]);

    this.view = new MapView({
      container: this.mapViewEl().nativeElement,
      map: this.map,
      center: [24.97, 45.94], // Centrul României
      zoom: 7,
      constraints: {
        minZoom: 5,
      },
    });

    this.view.when(() => {
      this.mapReady.set(true);
    });
  }

  ngOnDestroy(): void {
    if (this.view) {
      this.view.destroy();
    }
  }
}
