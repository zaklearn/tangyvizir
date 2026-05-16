/** Shared extraction interfaces for frontend/backend communication. */

export interface StudentRecord {
  region: string | null;
  academie: string | null;
  delegation: string | null;
  ville: string | null;
  niveau: string | null;
  nom: string | null;
  prenom: string | null;
}

export interface ExtractionResponse {
  success: boolean;
  language_detected: string;
  records: StudentRecord[];
  total_records: number;
  pages_processed: number;
  rejected_fields: number;
  duplicates_removed?: number;
  error?: string;
}
