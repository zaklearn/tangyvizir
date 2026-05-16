import { CommonModule } from '@angular/common';
import {
  Component,
  ElementRef,
  EventEmitter,
  HostBinding,
  Input,
  OnDestroy,
  OnInit,
  Output,
  ViewChild,
  inject,
  signal,
} from '@angular/core';
import { FormControl, ReactiveFormsModule } from '@angular/forms';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSelectModule } from '@angular/material/select';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { TranslateModule, TranslateService } from '@ngx-translate/core';
import { Subscription } from 'rxjs';

const MAX_BYTES = 20 * 1024 * 1024;
const ALLOWED_EXT = new Set(['.pdf', '.jpg', '.jpeg', '.png', '.webp', '.docx', '.xlsx']);

@Component({
  standalone: true,
  selector: 'app-upload-zone',
  templateUrl: './upload-zone.component.html',
  styleUrl: './upload-zone.component.scss',
  imports: [
    CommonModule,
    ReactiveFormsModule,
    MatIconModule,
    MatFormFieldModule,
    MatSelectModule,
    MatSnackBarModule,
    MatProgressSpinnerModule,
    TranslateModule,
  ],
})
export class UploadZoneComponent implements OnInit, OnDestroy {
  private readonly snackBar = inject(MatSnackBar);
  private readonly translate = inject(TranslateService);
  private langSub?: Subscription;

  @Input() isProcessing = false;

  @Output() readonly fileSelected = new EventEmitter<{
    file: File;
    languageHint: string;
  }>();

  @ViewChild('fileInput') fileInput?: ElementRef<HTMLInputElement>;

  @HostBinding('attr.dir') layoutDir: 'rtl' | 'ltr' = 'ltr';

  readonly isDragging = signal(false);

  readonly languageControl = new FormControl<string>('auto', { nonNullable: true });

  ngOnInit(): void {
    this.applyDir();
    this.langSub = this.translate.onLangChange.subscribe(() => this.applyDir());
  }

  ngOnDestroy(): void {
    this.langSub?.unsubscribe();
  }

  private applyDir(): void {
    this.layoutDir = this.translate.currentLang === 'ar' ? 'rtl' : 'ltr';
  }

  onZoneClick(event: MouseEvent): void {
    if (this.isProcessing) {
      event.preventDefault();
      return;
    }
    this.fileInput?.nativeElement.click();
  }

  onDragOver(event: DragEvent): void {
    event.preventDefault();
    event.stopPropagation();
    if (!this.isProcessing) {
      this.isDragging.set(true);
    }
  }

  onDragLeave(event: DragEvent): void {
    event.preventDefault();
    event.stopPropagation();
    this.isDragging.set(false);
  }

  onDrop(event: DragEvent): void {
    event.preventDefault();
    event.stopPropagation();
    this.isDragging.set(false);
    if (this.isProcessing) {
      return;
    }
    const file = event.dataTransfer?.files?.item(0);
    if (file) {
      this.validateAndEmit(file);
    }
  }

  onFileInputChange(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files?.item(0);
    input.value = '';
    if (file) {
      this.validateAndEmit(file);
    }
  }

  private validateAndEmit(file: File): void {
    if (file.size > MAX_BYTES) {
      this.snackBar.open(this.translate.instant('ERROR_FILE_SIZE'), '', {
        duration: 5000,
      });
      return;
    }

    const name = file.name || '';
    const lower = name.toLowerCase();
    const dot = lower.lastIndexOf('.');
    const ext = dot >= 0 ? lower.slice(dot) : '';
    if (!ALLOWED_EXT.has(ext)) {
      this.snackBar.open(this.translate.instant('ERROR_FILE_TYPE'), '', {
        duration: 5000,
      });
      return;
    }

    const languageHint = this.languageControl.value;
    this.fileSelected.emit({ file, languageHint });
  }
}
