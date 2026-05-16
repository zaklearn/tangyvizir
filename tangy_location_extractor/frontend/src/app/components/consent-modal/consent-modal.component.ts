import { CommonModule } from '@angular/common';
import {
  Component,
  signal,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCheckboxModule } from '@angular/material/checkbox';
import {
  MatDialogModule,
  MatDialogRef,
} from '@angular/material/dialog';
import { MatIconModule } from '@angular/material/icon';
import { TranslateModule } from '@ngx-translate/core';

const T_CONSENT_KEY = 'tle_consent';

@Component({
  standalone: true,
  selector: 'app-consent-modal',
  templateUrl: './consent-modal.component.html',
  styleUrl: './consent-modal.component.scss',
  imports: [
    CommonModule,
    MatDialogModule,
    MatCheckboxModule,
    MatButtonModule,
    MatIconModule,
    TranslateModule,
  ],
})
export class ConsentModalComponent {
  readonly agreed = signal(false);

  constructor(private readonly dialogRef: MatDialogRef<ConsentModalComponent, boolean>) {}

  toggleAgreed(checked: boolean): void {
    this.agreed.set(checked);
  }

  decline(): void {
    this.dialogRef.close(false);
    window.location.href = 'about:blank';
  }

  proceed(): void {
    if (!this.agreed()) {
      return;
    }
    const payload = { consented: true, timestamp: new Date().toISOString() };
    sessionStorage.setItem(T_CONSENT_KEY, JSON.stringify(payload));
    this.dialogRef.close(true);
  }
}
