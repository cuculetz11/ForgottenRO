import { Routes } from '@angular/router';
import { PanelPlaceholderComponent } from './pages/panel-placeholder/panel-placeholder.component';

export const routes: Routes = [
  {
    path: '',
    redirectTo: 'harta',
    pathMatch: 'full',
  },
  {
    path: 'harta',
    component: PanelPlaceholderComponent,
    data: {
      title: 'Explorează & Filtre',
      subtitle: 'Harta locurilor abandonate din România',
      description:
        'Aici va fi integrat panoul de filtre pe categorie, județ, acces, risc și comutatorul „Doar locuri accesibile legal” (FeatureFilter).',
      icon: 'filter_alt',
      taskId: 'M2 | A11',
      owner: 'Rareș',
    },
  },
  {
    path: 'excursie',
    component: PanelPlaceholderComponent,
    data: {
      title: 'Planificare Excursie',
      subtitle: '2–5 opriri ordonate optim (findBestSequence)',
      description:
        'Selectează 2–5 locuri de pe hartă pentru calculul rutei optime și salvarea excursiei în profil.',
      icon: 'route',
      taskId: 'M3 | C8 + A14',
      owner: 'Rareș & Cosmin',
    },
  },
  {
    path: 'plimbare',
    component: PanelPlaceholderComponent,
    data: {
      title: 'Modul Plimbare',
      subtitle: 'Traseu circular pe jos (30 / 60 / 90 min)',
      description:
        'Alege durata disponibilă și punctul de plecare pentru a genera un traseu circular pe jos prin locurile din apropiere.',
      icon: 'directions_walk',
      taskId: 'M3 | C9 + A15',
      owner: 'Rareș & Cosmin',
    },
  },
  {
    path: 'iesiri',
    component: PanelPlaceholderComponent,
    data: {
      title: 'Ieșiri în grup',
      subtitle: 'Organizare ieșiri și chat de grup live',
      description:
        'Lista ieșirilor deschise, formular de creare, alăturare („Mă alătur”) și chatul de grup în timp real.',
      icon: 'groups',
      taskId: 'M3 | C10 + M4 | C11',
      owner: 'Rareș & Alexia',
    },
  },
  {
    path: 'propune',
    component: PanelPlaceholderComponent,
    data: {
      title: 'Propune un loc nou',
      subtitle: 'Contribuție comunitate cu moderare',
      description:
        'Formular pentru propunerea unui loc abandonat nou, cu selectarea coordonatelor prin click pe hartă și încărcare poză.',
      icon: 'add_location_alt',
      taskId: 'M2 | C6 + B6',
      owner: 'Rareș & Alexia',
    },
  },
  {
    path: 'moderare',
    component: PanelPlaceholderComponent,
    data: {
      title: 'Panou Moderare',
      subtitle: 'Aprobare / respingere propuneri pending',
      description:
        'Accesibil moderatorilor și administratorilor pentru verificarea propunerilor noi.',
      icon: 'verified_user',
      taskId: 'M3 | C7 + B8',
      owner: 'Rareș & Alexia',
    },
  },
  {
    path: 'profil',
    component: PanelPlaceholderComponent,
    data: {
      title: 'Profil & Setări',
      subtitle: 'Mod descoperire, excursii salvate, badge-uri',
      description:
        'Gestionarea contului, a setării „Mod descoperire” (poze ascunse implicit) și a locurilor vizitate.',
      icon: 'person',
      taskId: 'M2 | C4 + B4',
      owner: 'Rareș & Alexia',
    },
  },
  {
    path: 'login',
    component: PanelPlaceholderComponent,
    data: {
      title: 'Autentificare / Înregistrare',
      subtitle: 'Cont Explorator (JWT + bcrypt)',
      description: 'Paginile de login și înregistrare conectate la /api/auth.',
      icon: 'login',
      taskId: 'M2 | C3 + M1 | B3',
      owner: 'Rareș & Alexia',
    },
  },
  {
    path: '**',
    redirectTo: 'harta',
  },
];
