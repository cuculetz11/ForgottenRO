import { Component, signal } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';
import { MatToolbarModule } from '@angular/material/toolbar';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTooltipModule } from '@angular/material/tooltip';

import { MapComponent } from './pages/map/map.component';

interface NavTab {
  label: string;
  route: string;
  icon: string;
}

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [
    RouterOutlet,
    RouterLink,
    RouterLinkActive,
    MatToolbarModule,
    MatButtonModule,
    MatIconModule,
    MatTooltipModule,
    MapComponent,
  ],
  templateUrl: './app.component.html',
  styleUrl: './app.component.scss',
})
export class AppComponent {
  readonly panelOpen = signal(true);

  readonly navTabs: NavTab[] = [
    { label: 'Hartă', route: '/harta', icon: 'map' },
    { label: 'Excursie', route: '/excursie', icon: 'route' },
    { label: 'Plimbare', route: '/plimbare', icon: 'directions_walk' },
    { label: 'Ieșiri în grup', route: '/iesiri', icon: 'groups' },
    { label: 'Propune loc', route: '/propune', icon: 'add_location_alt' },
  ];

  togglePanel(): void {
    this.panelOpen.update((v) => !v);
  }
}
