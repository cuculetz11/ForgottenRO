export type PlaceCategory =
  | 'fabrica'
  | 'conac'
  | 'cetate'
  | 'gara'
  | 'sanatoriu'
  | 'militar'
  | 'sat'
  | 'altele';

export type AccessLevel = 'public' | 'bilet' | 'privat' | 'interzis';
export type RiskLevel = 'scazut' | 'mediu' | 'ridicat';
export type PlaceStatus = 'accesibil' | 'pazit' | 'blocat' | 'demolat' | 'restaurat';

export interface Place {
  OBJECTID: number;
  nume: string;
  categorie: PlaceCategory;
  judet: string;
  acces: AccessLevel;
  risc: RiskLevel;
  stare: PlaceStatus;
  descriere: string;
  an_constructie?: number | string;
  cod_lmi?: string;
  sursa: 'osm' | 'lmi' | 'utilizator';
  osm_id?: string;
  rating_mediu: number;
  poza_url?: string;
}

