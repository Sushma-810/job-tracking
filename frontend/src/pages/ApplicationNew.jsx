import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import ApplicationForm from '../components/ApplicationForm.jsx';
import ErrorMessage from '../components/ErrorMessage.jsx';
import { createApplication } from '../services/applicationService.js';
import { getErrorMessage } from '../services/api.js';

export default function ApplicationNew() {
  const navigate = useNavigate();
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (data) => {
    setSubmitting(true);
    setError('');
    try {
      const created = await createApplication(data);
      navigate(created?.id ? `/applications/${created.id}` : '/applications');
    } catch (err) {
      setError(getErrorMessage(err));
      setSubmitting(false);
    }
  };

  return (
    <>
      <div className="page-head"><h1>New application</h1></div>
      <ErrorMessage message={error} />
      <ApplicationForm onSubmit={handleSubmit} onCancel={() => navigate('/applications')} submitting={submitting} submitLabel="Create application" />
    </>
  );
}
