import { useRef, useState } from 'react';
import ConfirmDialog from '../components/ConfirmDialog.jsx';
import EmptyState from '../components/EmptyState.jsx';
import ErrorMessage from '../components/ErrorMessage.jsx';
import Spinner from '../components/Spinner.jsx';
import useFetch from '../hooks/useFetch.js';
import { deleteResume, downloadResume, getResumes, uploadResume } from '../services/resumeService.js';
import { getErrorMessage } from '../services/api.js';
import { formatDate, formatFileSize } from '../utils/format.js';
import { toArray } from '../utils/applications.js';
import { validateResumeFile } from '../utils/validators.js';

export default function Resumes() {
  const { data, loading, error, reload } = useFetch(async () => toArray(await getResumes()));
  const inputRef = useRef(null);
  const [file, setFile] = useState(null);
  const [fileError, setFileError] = useState('');
  const [progress, setProgress] = useState(0);
  const [uploading, setUploading] = useState(false);
  const [actionError, setActionError] = useState('');
  const [toDelete, setToDelete] = useState(null);
  const [deleting, setDeleting] = useState(false);

  const handleSelect = (e) => {
    const chosen = e.target.files?.[0] || null;
    setActionError('');
    setProgress(0);
    const problem = chosen ? validateResumeFile(chosen) : '';
    setFileError(problem);
    setFile(problem ? null : chosen);
    if (problem && inputRef.current) inputRef.current.value = '';
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    const problem = validateResumeFile(file);
    if (problem) return setFileError(problem);
    setUploading(true);
    setActionError('');
    setProgress(0);
    try {
      await uploadResume(file, setProgress);
      setFile(null);
      if (inputRef.current) inputRef.current.value = '';
      reload();
    } catch (err) {
      setActionError(getErrorMessage(err));
    } finally {
      setUploading(false);
    }
  };

  const handleDownload = async (r) => {
    setActionError('');
    try {
      const blob = await downloadResume(r.id);
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = r.filename || 'resume';
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      setActionError(getErrorMessage(err));
    }
  };

  const handleDelete = async () => {
    setDeleting(true);
    try {
      await deleteResume(toDelete.id);
      setToDelete(null);
      reload();
    } catch (err) {
      setActionError(getErrorMessage(err));
      setToDelete(null);
    } finally {
      setDeleting(false);
    }
  };

  return (
    <>
      <div className="page-head"><h1>Resumes</h1></div>

      <form className="card" onSubmit={handleUpload} noValidate>
        <div className="field">
          <label htmlFor="resume-file">Upload a resume (PDF or DOCX, up to 5 MB)</label>
          <input id="resume-file" ref={inputRef} type="file" accept=".pdf,.docx" onChange={handleSelect} disabled={uploading} aria-invalid={fileError ? 'true' : 'false'} />
          {fileError && <p className="field-error" role="alert">{fileError}</p>}
        </div>
        {file && <p className="muted">{file.name} · {formatFileSize(file.size)}</p>}
        {uploading && (
          <div className="progress" role="progressbar" aria-valuemin={0} aria-valuemax={100} aria-valuenow={progress}>
            <div className="progress-bar" style={{ width: `${progress}%` }} />
            <span className="sr-only">{progress}%</span>
          </div>
        )}
        <button type="submit" className="btn btn-primary" disabled={!file || uploading}>
          {uploading ? `Uploading ${progress}%` : 'Upload resume'}
        </button>
      </form>

      <ErrorMessage message={actionError} />

      <div className="page-head sub-head"><h2>Your resumes</h2></div>
      {loading ? (
        <Spinner />
      ) : error ? (
        <ErrorMessage message={error} onRetry={reload} />
      ) : data.length === 0 ? (
        <div className="card"><EmptyState title="No resumes uploaded" message="Upload a PDF or DOCX to keep your resume here." /></div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr><th>File name</th><th>Size</th><th>Uploaded</th><th><span className="sr-only">Actions</span></th></tr>
            </thead>
            <tbody>
              {data.map((r) => (
                <tr key={r.id}>
                  <td>{r.filename}</td>
                  <td>{formatFileSize(r.file_size)}</td>
                  <td>{formatDate(r.uploaded_at || r.created_at)}</td>
                  <td className="row-actions">
                    <button type="button" className="btn btn-small" onClick={() => handleDownload(r)}>Download</button>
                    <button type="button" className="btn btn-small btn-danger" onClick={() => setToDelete(r)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <ConfirmDialog open={Boolean(toDelete)} title="Delete resume?" message={toDelete ? `${toDelete.filename} will be permanently deleted.` : ''} busy={deleting} onConfirm={handleDelete} onCancel={() => setToDelete(null)} />
    </>
  );
}
