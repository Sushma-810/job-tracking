import { useState } from 'react';
import { Link } from 'react-router-dom';
import ApplicationTable from '../components/ApplicationTable.jsx';
import ConfirmDialog from '../components/ConfirmDialog.jsx';
import EmptyState from '../components/EmptyState.jsx';
import ErrorMessage from '../components/ErrorMessage.jsx';
import Pagination from '../components/Pagination.jsx';
import Spinner from '../components/Spinner.jsx';
import useDebounce from '../hooks/useDebounce.js';
import useFetch from '../hooks/useFetch.js';
import { deleteApplication, getApplications } from '../services/applicationService.js';
import { getErrorMessage } from '../services/api.js';
import { normalizeApplications } from '../utils/applications.js';
import { PAGE_SIZE, STATUSES } from '../utils/constants.js';
import { label } from '../utils/format.js';

export default function Applications() {
  const [search, setSearch] = useState('');
  const [status, setStatus] = useState('');
  const [location, setLocation] = useState('');
  const [sortOrder, setSortOrder] = useState('desc');
  const [page, setPage] = useState(1);
  const [toDelete, setToDelete] = useState(null);
  const [deleting, setDeleting] = useState(false);
  const [actionError, setActionError] = useState('');

  const debSearch = useDebounce(search);
  const debLocation = useDebounce(location);

  const { data, loading, error, reload } = useFetch(async () => {
    const params = { page, page_size: PAGE_SIZE, sort_order: sortOrder };
    if (debSearch.trim()) params.search = debSearch.trim();
    if (status) params.status = status;
    if (debLocation.trim()) params.location = debLocation.trim();
    return normalizeApplications(await getApplications(params), params);
  }, [debSearch, status, debLocation, sortOrder, page]);

  const filtersActive = Boolean(search || status || location);
  const totalPages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1;

  // Changing any filter goes back to page 1.
  const onFilter = (setter) => (e) => {
    setter(e.target.value);
    setPage(1);
  };

  const confirmDelete = async () => {
    setDeleting(true);
    setActionError('');
    try {
      await deleteApplication(toDelete.id);
      setToDelete(null);
      if (data.items.length === 1 && page > 1) setPage(page - 1);
      else reload();
    } catch (err) {
      setActionError(getErrorMessage(err));
      setToDelete(null);
    } finally {
      setDeleting(false);
    }
  };

  return (
    <>
      <div className="page-head">
        <h1>Applications</h1>
        <Link className="btn btn-primary" to="/applications/new">Add application</Link>
      </div>

      <div className="card filters">
        <input type="search" aria-label="Search by company or job title" placeholder="Search company or job title" value={search} onChange={onFilter(setSearch)} />
        <select aria-label="Filter by status" value={status} onChange={onFilter(setStatus)}>
          <option value="">All statuses</option>
          {STATUSES.map((s) => <option key={s} value={s}>{label(s)}</option>)}
        </select>
        <input type="search" aria-label="Filter by location" placeholder="Location" value={location} onChange={onFilter(setLocation)} />
        <select aria-label="Sort by application date" value={sortOrder} onChange={onFilter(setSortOrder)}>
          <option value="desc">Newest first</option>
          <option value="asc">Oldest first</option>
        </select>
      </div>

      <ErrorMessage message={actionError} />

      {loading && !data ? (
        <Spinner />
      ) : error ? (
        <ErrorMessage message={error} onRetry={reload} />
      ) : data.items.length === 0 ? (
        <div className="card">
          <EmptyState
            title={filtersActive ? 'No matching applications' : 'No applications yet'}
            message={filtersActive ? 'Try changing or clearing your filters.' : 'Add your first application to start tracking.'}
            action={!filtersActive && <Link className="btn btn-primary" to="/applications/new">Add application</Link>}
          />
        </div>
      ) : (
        <>
          <ApplicationTable applications={data.items} onDelete={setToDelete} />
          <Pagination page={page} totalPages={totalPages} onChange={setPage} />
        </>
      )}

      <ConfirmDialog
        open={Boolean(toDelete)}
        title="Delete application?"
        message={toDelete ? `This will permanently delete your application to ${toDelete.company_name} (${toDelete.job_title}).` : ''}
        busy={deleting}
        onConfirm={confirmDelete}
        onCancel={() => setToDelete(null)}
      />
    </>
  );
}
