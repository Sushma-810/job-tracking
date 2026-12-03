import { useState } from 'react';
import ConfirmDialog from '../components/ConfirmDialog.jsx';
import EmptyState from '../components/EmptyState.jsx';
import ErrorMessage from '../components/ErrorMessage.jsx';
import InterviewForm from '../components/InterviewForm.jsx';
import InterviewTable from '../components/InterviewTable.jsx';
import Spinner from '../components/Spinner.jsx';
import useFetch from '../hooks/useFetch.js';
import { createInterview, deleteInterview, getAllInterviews, updateInterview } from '../services/interviewService.js';
import { getErrorMessage } from '../services/api.js';

export default function Interviews() {
  const { data, loading, error, reload } = useFetch(getAllInterviews);
  const [modal, setModal] = useState(null); // { item } | null
  const [toDelete, setToDelete] = useState(null);
  const [busy, setBusy] = useState(false);
  const [formError, setFormError] = useState('');
  const [actionError, setActionError] = useState('');

  const handleSave = async ({ application_id, payload }) => {
    setBusy(true);
    setFormError('');
    try {
      if (modal.item) await updateInterview(modal.item.id, payload);
      else await createInterview(application_id, payload);
      setModal(null);
      reload();
    } catch (err) {
      setFormError(getErrorMessage(err));
    } finally {
      setBusy(false);
    }
  };

  const handleDelete = async () => {
    setBusy(true);
    setActionError('');
    try {
      await deleteInterview(toDelete.id);
      setToDelete(null);
      reload();
    } catch (err) {
      setActionError(getErrorMessage(err));
      setToDelete(null);
    } finally {
      setBusy(false);
    }
  };

  const sorted = data ? [...data.interviews].sort((x, y) => new Date(y.interview_date) - new Date(x.interview_date)) : [];

  return (
    <>
      <div className="page-head">
        <h1>Interviews</h1>
        <button
          type="button"
          className="btn btn-primary"
          disabled={!data || data.applications.length === 0}
          onClick={() => { setFormError(''); setModal({ item: null }); }}
        >
          Add interview
        </button>
      </div>
      <ErrorMessage message={actionError} />

      {loading ? (
        <Spinner />
      ) : error ? (
        <ErrorMessage message={error} onRetry={reload} />
      ) : data.applications.length === 0 ? (
        <div className="card"><EmptyState title="Add an application first" message="Interviews are linked to job applications." /></div>
      ) : sorted.length === 0 ? (
        <div className="card"><EmptyState title="No interviews yet" message="Add an interview when one is scheduled." /></div>
      ) : (
        <InterviewTable
          interviews={sorted}
          showApplication
          onEdit={(item) => { setFormError(''); setModal({ item }); }}
          onDelete={setToDelete}
        />
      )}

      {modal && (
        <InterviewForm
          initial={modal.item}
          applications={data.applications}
          onSubmit={handleSave}
          onClose={() => setModal(null)}
          submitting={busy}
          serverError={formError}
        />
      )}
      <ConfirmDialog open={Boolean(toDelete)} title="Delete interview?" message="This interview will be permanently deleted." busy={busy} onConfirm={handleDelete} onCancel={() => setToDelete(null)} />
    </>
  );
}
