import api from './api.js';
import { getApplications } from './applicationService.js';
import { toArray } from '../utils/applications.js';

export const getInterviews = (applicationId) =>
  api.get(`/api/applications/${applicationId}/interviews`).then((r) => toArray(r.data));

export const createInterview = (applicationId, data) =>
  api.post(`/api/applications/${applicationId}/interviews`, data).then((r) => r.data);

// NOTE: update/delete endpoints are not in the original API list. These are the
// assumed routes; change them here if your backend uses different ones.
export const updateInterview = (id, data) => api.put(`/api/interviews/${id}`, data).then((r) => r.data);
export const deleteInterview = (id) => api.delete(`/api/interviews/${id}`).then((r) => r.data);

// There is no "all interviews" endpoint, so collect them per application.
export async function getAllInterviews() {
  const applications = toArray(await getApplications());
  const groups = await Promise.all(
    applications.map((app) =>
      getInterviews(app.id)
        .then((list) =>
          list.map((i) => ({
            ...i,
            application_id: app.id,
            company_name: app.company_name,
            job_title: app.job_title,
          }))
        )
        .catch(() => [])
    )
  );
  return { applications, interviews: groups.flat() };
}
