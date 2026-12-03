import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import ApplicationTable from '../components/ApplicationTable.jsx';
import { normalizeApplications } from '../utils/applications.js';

const apps = [
  { id: 1, company_name: 'Acme', job_title: 'Developer', location: 'Chennai', job_type: 'FULL_TIME', application_date: '2026-03-01', status: 'APPLIED' },
  { id: 2, company_name: 'Globex', job_title: 'Designer', location: 'Remote', job_type: 'CONTRACT', application_date: '2026-04-01', status: 'REJECTED' },
];

describe('ApplicationTable', () => {
  it('renders a row per application with status badges', () => {
    render(<MemoryRouter><ApplicationTable applications={apps} onDelete={vi.fn()} /></MemoryRouter>);
    expect(screen.getByText('Acme')).toBeInTheDocument();
    expect(screen.getByText('Globex')).toBeInTheDocument();
    expect(screen.getByText('Applied')).toBeInTheDocument();
    expect(screen.getByText('Rejected')).toBeInTheDocument();
    expect(screen.getAllByRole('row')).toHaveLength(3); // header + 2
  });

  it('calls onDelete with the chosen application', async () => {
    const onDelete = vi.fn();
    render(<MemoryRouter><ApplicationTable applications={apps} onDelete={onDelete} /></MemoryRouter>);
    await userEvent.click(screen.getAllByRole('button', { name: 'Delete' })[1]);
    expect(onDelete).toHaveBeenCalledWith(apps[1]);
  });
});

describe('normalizeApplications', () => {
  it('filters, sorts and paginates a plain array', () => {
    expect(normalizeApplications(apps, { status: 'APPLIED', page: 1, page_size: 10 }).items.map((a) => a.id)).toEqual([1]);
    expect(normalizeApplications(apps, { search: 'glob', page: 1, page_size: 10 }).items.map((a) => a.id)).toEqual([2]);
    expect(normalizeApplications(apps, { sort_order: 'desc', page: 1, page_size: 10 }).items.map((a) => a.id)).toEqual([2, 1]);
    expect(normalizeApplications(apps, { sort_order: 'asc', page: 2, page_size: 1 })).toEqual({ items: [apps[1]], total: 2 });
  });
  it('passes through { items, total } responses', () => {
    expect(normalizeApplications({ items: [apps[0]], total: 25 })).toEqual({ items: [apps[0]], total: 25 });
  });
});
