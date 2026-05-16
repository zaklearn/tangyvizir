import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

import { environment } from '../../environments/environment';
import { ExtractionResponse } from '../models/extraction.models';

@Injectable({ providedIn: 'root' })
export class ExtractService {
  private apiUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  extractFromFile(file: File, languageHint: string): Observable<ExtractionResponse> {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('language_hint', languageHint);
    return this.http.post<ExtractionResponse>(`${this.apiUrl}/extract`, formData);
  }

  checkHealth(): Observable<{ status: string }> {
    return this.http.get<{ status: string }>(`${this.apiUrl}/health`);
  }
}
