import { formatDateTime, label } from '../utils/format.js';

export default function InterviewTable({ interviews, showApplication, onEdit, onDelete }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Date</th>
            {showApplication && <th>Application</th>}
            <th>Type</th>
            <th>Interviewer</th>
            <th>Result</th>
            <th>Link</th>
            <th><span className="sr-only">Actions</span></th>
          </tr>
        </thead>
        <tbody>
          {interviews.map((i) => (
            <tr key={i.id}>
              <td>{formatDateTime(i.interview_date)}</td>
              {showApplication && <td>{i.company_name} – {i.job_title}</td>}
              <td>{label(i.interview_type)}</td>
              <td>{i.interviewer || '—'}</td>
              <td><span className={`badge result-${(i.result || '').toLowerCase()}`}>{label(i.result)}</span></td>
              <td>
                {i.meeting_link ? (
                  <a href={i.meeting_link} target="_blank" rel="noopener noreferrer">Join</a>
                ) : '—'}
              </td>
              <td className="row-actions">
                <button type="button" className="btn btn-small" onClick={() => onEdit(i)}>Edit</button>
                <button type="button" className="btn btn-small btn-danger" onClick={() => onDelete(i)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
