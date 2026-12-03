import { useNavigate } from 'react-router-dom';
import useAuth from '../hooks/useAuth.js';
import useFetch from '../hooks/useFetch.js';
import { getHealth } from '../services/dashboardService.js';
import { formatDate } from '../utils/format.js';

export default function Profile() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const health = useFetch(getHealth);

  return (
    <>
      <div className="page-head"><h1>Profile</h1></div>
      <section className="card">
        <dl className="details">
          <div><dt>Full name</dt><dd>{user?.full_name || '—'}</dd></div>
          <div><dt>Email</dt><dd>{user?.email || '—'}</dd></div>
          {user?.created_at && <div><dt>Member since</dt><dd>{formatDate(user.created_at)}</dd></div>}
        </dl>
        <div className="actions">
          <button type="button" className="btn" onClick={() => { logout(); navigate('/login', { replace: true }); }}>
            Log out
          </button>
        </div>
      </section>

      <section className="card">
        <div className="card-head">
          <h2>Backend connection</h2>
          <button type="button" className="btn btn-small" onClick={health.reload}>Check again</button>
        </div>
        {health.loading ? (
          <p className="muted">Checking…</p>
        ) : health.error ? (
          <p className="alert alert-error" role="alert">Unavailable: {health.error}</p>
        ) : (
          <p className="alert alert-success" role="status">API is reachable.</p>
        )}
      </section>
    </>
  );
}
