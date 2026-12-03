import { Link } from 'react-router-dom';
import Spinner from '../components/Spinner.jsx';
import ErrorMessage from '../components/ErrorMessage.jsx';
import EmptyState from '../components/EmptyState.jsx';
import StatusBadge from '../components/StatusBadge.jsx';
import useFetch from '../hooks/useFetch.js';
import { getDashboardStats } from '../services/dashboardService.js';
import { STATUSES } from '../utils/constants.js';
import { formatDate, formatDateTime, label } from '../utils/format.js';

// Accepts { total_applications, by_status: { SAVED: 1 } } or flat keys like { saved: 1 }.
const countFor = (stats, status) =>
  stats.by_status?.[status] ?? stats[status.toLowerCase()] ?? stats[`${status.toLowerCase()}_count`] ?? 0;

export default function Dashboard() {
  const { data: stats, loading, error, reload } = useFetch(getDashboardStats);

  if (loading) return <Spinner />;
  if (error) return <ErrorMessage message={error} onRetry={reload} />;

  const total = stats.total_applications ?? stats.total ?? 0;
  const recent = stats.recent_applications || [];
  const upcoming = stats.upcoming_interviews || [];

  return (
    <>
      <div className="page-head"><h1>Dashboard</h1></div>

      <div className="stat-grid">
        <div className="stat stat-total">
          <span className="stat-value">{total}</span>
          <span className="stat-label">Total applications</span>
        </div>
        {STATUSES.map((s) => (
          <div className="stat" key={s}>
            <span className="stat-value">{countFor(stats, s)}</span>
            <span className="stat-label">{label(s)}</span>
          </div>
        ))}
      </div>

      <div className="two-col">
        <section className="card">
          <div className="card-head">
            <h2>Recent applications</h2>
            <Link to="/applications">View all</Link>
          </div>
          {recent.length === 0 ? (
            <EmptyState title="No applications yet" message="Add your first application to start tracking." action={<Link className="btn btn-primary" to="/applications/new">Add application</Link>} />
          ) : (
            <ul className="list">
              {recent.map((a) => (
                <li key={a.id}>
                  <div>
                    <Link to={`/applications/${a.id}`}><strong>{a.company_name}</strong></Link>
                    <div className="muted">{a.job_title} · {formatDate(a.application_date)}</div>
                  </div>
                  <StatusBadge value={a.status} />
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="card">
          <div className="card-head">
            <h2>Upcoming interviews</h2>
            <Link to="/interviews">View all</Link>
          </div>
          {upcoming.length === 0 ? (
            <EmptyState title="No upcoming interviews" message="Interviews you schedule will appear here." />
          ) : (
            <ul className="list">
              {upcoming.map((i) => (
                <li key={i.id}>
                  <div>
                    <strong>{i.company_name || 'Interview'}</strong>
                    <div className="muted">{label(i.interview_type)} · {formatDateTime(i.interview_date)}</div>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </>
  );
}
