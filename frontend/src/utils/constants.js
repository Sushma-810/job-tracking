export const STATUSES = ['SAVED', 'APPLIED', 'SCREENING', 'INTERVIEW', 'OFFER', 'REJECTED', 'ACCEPTED'];
export const JOB_TYPES = ['FULL_TIME', 'PART_TIME', 'CONTRACT', 'INTERNSHIP', 'FREELANCE'];
export const INTERVIEW_TYPES = ['HR', 'TECHNICAL', 'MANAGERIAL', 'FINAL'];
export const INTERVIEW_RESULTS = ['PENDING', 'PASSED', 'FAILED'];

export const PAGE_SIZE = 10;
export const MAX_RESUME_SIZE = 5 * 1024 * 1024; // 5 MB
export const ALLOWED_RESUME_EXTENSIONS = ['pdf', 'docx'];
export const ALLOWED_RESUME_MIME_TYPES = [
  'application/pdf',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
];
