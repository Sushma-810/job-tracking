export const toArray = (data) => (Array.isArray(data) ? data : data?.items || []);

// The backend may return either { items, total } (server-side paging) or a plain array.
// For a plain array we filter, sort and paginate here so the UI works either way.
export function normalizeApplications(data, p = {}) {
  if (!Array.isArray(data)) {
    const items = data?.items || [];
    return { items, total: data?.total ?? items.length };
  }
  const s = (p.search || '').toLowerCase();
  const loc = (p.location || '').toLowerCase();
  let list = [...data];
  if (s) list = list.filter((a) => [a.company_name, a.job_title].some((v) => (v || '').toLowerCase().includes(s)));
  if (p.status) list = list.filter((a) => a.status === p.status);
  if (loc) list = list.filter((a) => (a.location || '').toLowerCase().includes(loc));
  list.sort((a, b) => {
    const diff = new Date(a.application_date) - new Date(b.application_date);
    return p.sort_order === 'asc' ? diff : -diff;
  });
  const size = p.page_size || list.length || 1;
  const start = ((p.page || 1) - 1) * size;
  return { items: list.slice(start, start + size), total: list.length };
}
