export const environment = {
  production: false,
  arcgisApiKey: 'YOUR_ARCGIS_LOCATION_PLATFORM_API_KEY',
  /**
   * URL-ul Hosted Feature Layer din ArcGIS Online (Task A4).
   * Dacă rămâne gol, harta încarcă automat /data/locuri_initiale.geojson ca GeoJSONLayer.
   */
  locuriFeatureLayerUrl: 'https://services.arcgis.com/m1dqPmQ9oVm7FmmL/arcgis/rest/services/Locuri_Abandonate/FeatureServer/0',
  /**
   * URL-ul Hosted Feature Layer Judete_RO (Task A5).
   * Dacă rămâne gol, harta încarcă automat /data/judete_ro.geojson ca GeoJSONLayer.
   */
  judeteFeatureLayerUrl: 'https://services.arcgis.com/m1dqPmQ9oVm7FmmL/arcgis/rest/services/Judete_RO/FeatureServer/0',
  /**
   * URL-ul backend-ului Flask (Alexia – Task B2).
   */
  apiBaseUrl: 'http://localhost:5000/api',
  /**
   * Configurare Supabase (Alexia – Task C2).
   */
  supabaseUrl: '',
  supabaseAnonKey: '',
};

