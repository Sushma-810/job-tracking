import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ApplicationForm from '../components/ApplicationForm.jsx';

describe('ApplicationForm', () => {
  it('shows errors when required fields are empty', async () => {
    const onSubmit = vi.fn();
    render(<ApplicationForm onSubmit={onSubmit} />);
    await userEvent.click(screen.getByRole('button', { name: /save application/i }));
    expect(screen.getByText('Company name is required.')).toBeInTheDocument();
    expect(screen.getByText('Job title is required.')).toBeInTheDocument();
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it('rejects an invalid job URL', async () => {
    render(<ApplicationForm onSubmit={vi.fn()} />);
    await userEvent.type(screen.getByLabelText('Company name'), 'Acme');
    await userEvent.type(screen.getByLabelText('Job title'), 'Developer');
    await userEvent.type(screen.getByLabelText('Job URL'), 'not-a-url');
    await userEvent.click(screen.getByRole('button', { name: /save application/i }));
    expect(screen.getByText(/valid URL/)).toBeInTheDocument();
  });

  it('submits cleaned data', async () => {
    const onSubmit = vi.fn();
    render(<ApplicationForm onSubmit={onSubmit} />);
    await userEvent.type(screen.getByLabelText('Company name'), '  Acme  ');
    await userEvent.type(screen.getByLabelText('Job title'), 'Developer');
    await userEvent.selectOptions(screen.getByLabelText('Status'), 'APPLIED');
    await userEvent.click(screen.getByRole('button', { name: /save application/i }));
    expect(onSubmit).toHaveBeenCalledTimes(1);
    expect(onSubmit.mock.calls[0][0]).toMatchObject({ company_name: 'Acme', job_title: 'Developer', status: 'APPLIED' });
  });

  it('pre-fills values when editing', () => {
    render(<ApplicationForm initial={{ company_name: 'Globex', job_title: 'QA', status: 'OFFER', application_date: '2026-02-03T00:00:00Z' }} onSubmit={vi.fn()} />);
    expect(screen.getByLabelText('Company name')).toHaveValue('Globex');
    expect(screen.getByLabelText('Application date')).toHaveValue('2026-02-03');
  });
});
