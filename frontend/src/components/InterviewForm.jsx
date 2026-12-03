import { useState } from 'react';
import Modal from './Modal.jsx';
import FormField from './FormField.jsx';
import { INTERVIEW_TYPES, INTERVIEW_RESULTS } from '../utils/constants.js';
import { label, toLocalInput } from '../utils/format.js';
import { validateInterview } from '../utils/validators.js';

// Pass `applications` to show an application picker (used on the Interviews page).
export default function InterviewForm({ initial, applications, onSubmit, onClose, submitting, serverError }) {
  const [values, setValues] = useState({
    application_id: initial?.application_id || '',
    interview_date: toLocalInput(initial?.interview_date),
    interview_type: initial?.interview_type || 'HR',
    interviewer: initial?.interviewer || '',
    meeting_link: initial?.meeting_link || '',
    notes: initial?.notes || '',
    result: initial?.result || 'PENDING',
  });
  const [errors, setErrors] = useState({});
  const needsApplication = Boolean(applications) && !initial;

  const handleChange = (e) => {
    const { name, value } = e.target;
    setValues((v) => ({ ...v, [name]: value }));
    if (errors[name]) setErrors((er) => ({ ...er, [name]: undefined }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const found = validateInterview(values, { requireApplication: needsApplication });
    setErrors(found);
    if (Object.keys(found).length) return;
    onSubmit({
      application_id: values.application_id,
      payload: {
        interview_date: new Date(values.interview_date).toISOString(),
        interview_type: values.interview_type,
        interviewer: values.interviewer.trim() || null,
        meeting_link: values.meeting_link.trim() || null,
        notes: values.notes.trim() || null,
        result: values.result,
      },
    });
  };

  return (
    <Modal title={initial ? 'Edit interview' : 'Add interview'} onClose={onClose}>
      <form onSubmit={handleSubmit} noValidate>
        {serverError && <div className="alert alert-error" role="alert">{serverError}</div>}
        {needsApplication && (
          <FormField label="Application" name="application_id" as="select" value={values.application_id} onChange={handleChange} error={errors.application_id}>
            <option value="">Select an application</option>
            {applications.map((a) => (
              <option key={a.id} value={a.id}>{a.company_name} – {a.job_title}</option>
            ))}
          </FormField>
        )}
        <FormField label="Interview date and time" name="interview_date" type="datetime-local" value={values.interview_date} onChange={handleChange} error={errors.interview_date} />
        <FormField label="Interview type" name="interview_type" as="select" value={values.interview_type} onChange={handleChange} error={errors.interview_type}>
          {INTERVIEW_TYPES.map((t) => <option key={t} value={t}>{label(t)}</option>)}
        </FormField>
        <FormField label="Interviewer" name="interviewer" value={values.interviewer} onChange={handleChange} maxLength={150} />
        <FormField label="Meeting link" name="meeting_link" type="url" placeholder="https://" value={values.meeting_link} onChange={handleChange} error={errors.meeting_link} />
        <FormField label="Result" name="result" as="select" value={values.result} onChange={handleChange} error={errors.result}>
          {INTERVIEW_RESULTS.map((r) => <option key={r} value={r}>{label(r)}</option>)}
        </FormField>
        <FormField label="Notes" name="notes" as="textarea" rows={3} value={values.notes} onChange={handleChange} maxLength={2000} />
        <div className="actions">
          <button type="button" className="btn" onClick={onClose} disabled={submitting}>Cancel</button>
          <button type="submit" className="btn btn-primary" disabled={submitting}>
            {submitting ? 'Saving…' : 'Save interview'}
          </button>
        </div>
      </form>
    </Modal>
  );
}
