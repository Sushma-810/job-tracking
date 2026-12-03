import { useState } from 'react';
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom';
import ApplicationForm from '../components/ApplicationForm.jsx';
import ConfirmDialog from '../components/ConfirmDialog.jsx';
import EmptyState from '../components/EmptyState.jsx';
import ErrorMessage from '../components/ErrorMessage.jsx';
import InterviewForm from '../components/InterviewForm.jsx';
import InterviewTable from '../components/InterviewTable.jsx';
import Spinner from '../components/Spinner.jsx';
import StatusBadge from '../components/StatusBadge.jsx';
import useFetch from '../hooks/useFetch.js';
import { deleteApplication, getApplication, updateApplication } from '../services/applicationService.js';
import { createInterview, deleteInterview, getInterviews, updateInterview } from '../services/interviewService.js';
import { getErrorMessage } from '../services/api.js';
import { formatDate, label } from '../utils/format.js';

export default function ApplicationDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  const editing = searchParams.get('edit') === 'true';

  const app = useFetch(() => getApplication(id), [id]);
  const interviews = useFetch(() => getInterviews(id), [id]);

  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [confirmApp, setConfirmApp] = useState(false);
  const [busy, setBusy] = useState(false);
  const [interviewModal, setInterviewModal] = useState(null); // { item } | null
  const [interviewError, setInterviewError] = useState('');
  const [interviewToDelete, setInterviewToDelete] = useState(null);

  const setEditing = (on) => setSearchParams(on ? { edit: 'true' } : {});

  if (app.loading) return <Spinner />;
  if (app.error) return <ErrorMessage message={app.error} onRetry={app.reload} />;
  const a = app.data;

  const handleSave = async (data) => {
    setSaving(true);
    setError('');
    try {
      await updateApplication(id, data);
      app.reload();
      setEditing(false);
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    setBusy(true);
    try {
      await deleteApplication(id);
      navigate('/applications', { replace: true });
    } catch (err) {
      setError(getErrorMessage(err));
      setConfirmApp(false);
      setBusy(false);
    }
  };

  const handleInterviewSave = async ({ payload }) => {
    setBusy(true);
    setInterviewError('');
    try {
      if (interviewModal.item) await updateInterview(interviewModal.item.id, payload);
      else await createInterview(id, payload);
      setInterviewModal(null);
      interviews.reload();
    } catch (err) {
      setInterviewError(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const handleInterviewDelete = async () => {
    setBusy(true);
    try {
      await deleteInterview(interviewToDelete.id);
      setInterviewToDelete(null);
      interviews.reload();
    } catch (err) {
      setError(getErrorMessage(err));
      setInterviewToDelete(null);
    } finally {
      setBusy(false);
    }
  };

  return (
    <>
      <div className="page-head">
        <h1>{a.company_name}</h1>
        <div className="row-actions">
          <Link className="btn" to="/applications">Back to list</Link>
          {!editing && <button type="button" className="btn" onClick={() => setEditing(true)}>Edit</button>}
          <button type="button" className="btn btn-danger" onClick={() => setConfirmApp(true)}>Delete</button>
        </div>
      </div>

      <ErrorMessage message={error} />

      {editing ? (
        <ApplicationForm initial={a} onSubmit={handleSave} onCancel={() => setEditing(false)} submitting={saving} submitLabel="Save changes" />
      ) : (
        <section className="card">
          <dl className="details">
            <div><dt>Job title</dt><dd>{a.job_title}</dd></div>
            <div><dt>Status</dt><dd><StatusBadge value={a.status} /></dd></div>
            <div><dt>Location</dt><dd>{a.location || '—'}</dd></div>
            <div><dt>Job type</dt><dd>{label(a.job_type) || '—'}</dd></div>
            <div><dt>Application date</dt><dd>{formatDate(a.application_date)}</dd></div>
            <div><dt>Salary range</dt><dd>{a.salary_range || '—'}</dd></div>
            <div className="full">
              <dt>Job URL</dt>
              <dd>{a.job_url ? <a href={a.job_url} target="_blank" rel="noopener noreferrer">{a.job_url}</a> : '—'}</dd>
            </div>
            <div className="full"><dt>Notes</dt><dd className="pre">{a.notes || '—'}</dd></div>
          </dl>
        </section>
      )}

      <div className="page-head sub-head">
        <h2>Interviews</h2>
        <button type="button" className="btn btn-primary" onClick={() => { setInterviewError(''); setInterviewModal({ item: null }); }}>
          Add interview
        </button>
      </div>
      {interviews.loading ? (
        <Spinner />
      ) : interviews.error ? (
        <ErrorMessage message={interviews.error} onRetry={interviews.reload} />
      ) : interviews.data.length === 0 ? (
        <div className="card"><EmptyState title="No interviews yet" message="Add an interview when one is scheduled." /></div>
      ) : (
        <InterviewTable
          interviews={interviews.data}
          onEdit={(item) => { setInterviewError(''); setInterviewModal({ item }); }}
          onDelete={setInterviewToDelete}
        />
      )}

      {interviewModal && (
        <InterviewForm
          initial={interviewModal.item}
          onSubmit={handleInterviewSave}
          onClose={() => setInterviewModal(null)}
          submitting={busy}
          serverError={interviewError}
        />
      )}
      <ConfirmDialog open={confirmApp} title="Delete application?" message={`This will permanently delete your application to ${a.company_name}.`} busy={busy} onConfirm={handleDelete} onCancel={() => setConfirmApp(false)} />
      <ConfirmDialog open={Boolean(interviewToDelete)} title="Delete interview?" message="This interview will be permanently deleted." busy={busy} onConfirm={handleInterviewDelete} onCancel={() => setInterviewToDelete(null)} />
    </>
  );
}
