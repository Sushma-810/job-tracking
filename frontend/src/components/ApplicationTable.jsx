import { Link } from 'react-router-dom';
import StatusBadge from './StatusBadge.jsx';
import { formatDate, label } from '../utils/format.js';

export default function ApplicationTable({ applications, onDelete }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Company</th>
            <th>Job title</th>
            <th>Location</th>
            <th>Type</th>
            <th>Applied on</th>
            <th>Status</th>
            <th><span className="sr-only">Actions</span></th>
          </tr>
        </thead>
        <tbody>
          {applications.map((a) => (
            <tr key={a.id}>
              <td><Link to={`/applications/${a.id}`}><strong>{a.company_name}</strong></Link></td>
              <td>{a.job_title}</td>
              <td>{a.location || '—'}</td>
              <td>{label(a.job_type) || '—'}</td>
              <td>{formatDate(a.application_date)}</td>
              <td><StatusBadge value={a.status} /></td>
              <td className="row-actions">
                <Link className="btn btn-small" to={`/applications/${a.id}`}>View</Link>
                <Link className="btn btn-small" to={`/applications/${a.id}?edit=true`}>Edit</Link>
                <button type="button" className="btn btn-small btn-danger" onClick={() => onDelete(a)}>Delete</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
