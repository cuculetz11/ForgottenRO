import { Component, inject } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatChipsModule } from '@angular/material/chips';

@Component({
  selector: 'app-panel-placeholder',
  standalone: true,
  imports: [MatCardModule, MatIconModule, MatChipsModule],
  template: `
    <div class="panel-wrap">
      <mat-card appearance="outlined">
        <mat-card-header>
          <mat-icon mat-card-avatar>{{ icon }}</mat-icon>
          <mat-card-title>{{ title }}</mat-card-title>
          <mat-card-subtitle>{{ subtitle }}</mat-card-subtitle>
        </mat-card-header>
        <mat-card-content>
          <p class="desc">{{ description }}</p>
          <mat-chip-set>
            <mat-chip>{{ taskId }}</mat-chip>
            <mat-chip>{{ owner }}</mat-chip>
          </mat-chip-set>
        </mat-card-content>
      </mat-card>
    </div>
  `,
  styles: [`
    .panel-wrap {
      padding: 16px;
    }
    .desc {
      margin: 12px 0 16px;
      color: #4b5563;
      line-height: 1.5;
    }
  `],
})
export class PanelPlaceholderComponent {
  private readonly route = inject(ActivatedRoute);
  readonly title = this.route.snapshot.data['title'] ?? 'Panou';
  readonly subtitle = this.route.snapshot.data['subtitle'] ?? 'ForgottenRO';
  readonly description = this.route.snapshot.data['description'] ?? '';
  readonly icon = this.route.snapshot.data['icon'] ?? 'explore';
  readonly taskId = this.route.snapshot.data['taskId'] ?? 'M2';
  readonly owner = this.route.snapshot.data['owner'] ?? 'Echipă';
}

