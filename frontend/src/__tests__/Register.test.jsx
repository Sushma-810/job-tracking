import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext.jsx';
import Register from '../pages/Register.jsx';

const renderRegister = (register = vi.fn()) =>
  render(
    <AuthContext.Provider value={{ register, isAuthenticated: false, loading: false }}>
      <MemoryRouter><Register /></MemoryRouter>
    </AuthContext.Provider>
  );

describe('Register page', () => {
  it('shows required-field errors', async () => {
    renderRegister();
    await userEvent.click(screen.getByRole('button', { name: /create account/i }));
    expect(screen.getByText('Full name is required.')).toBeInTheDocument();
    expect(screen.getByText('Email is required.')).toBeInTheDocument();
    expect(screen.getByText('Password is required.')).toBeInTheDocument();
  });

  it('shows an error when passwords do not match', async () => {
    const register = vi.fn();
    renderRegister(register);
    await userEvent.type(screen.getByLabelText('Full name'), 'Asha Rao');
    await userEvent.type(screen.getByLabelText('Email'), 'asha@example.com');
    await userEvent.type(screen.getByLabelText('Password'), 'abcdef12');
    await userEvent.type(screen.getByLabelText('Confirm password'), 'different1');
    await userEvent.click(screen.getByRole('button', { name: /create account/i }));
    expect(screen.getByText('Passwords do not match.')).toBeInTheDocument();
    expect(register).not.toHaveBeenCalled();
  });

  it('submits valid data', async () => {
    const register = vi.fn().mockResolvedValue({});
    renderRegister(register);
    await userEvent.type(screen.getByLabelText('Full name'), 'Asha Rao');
    await userEvent.type(screen.getByLabelText('Email'), 'asha@example.com');
    await userEvent.type(screen.getByLabelText('Password'), 'abcdef12');
    await userEvent.type(screen.getByLabelText('Confirm password'), 'abcdef12');
    await userEvent.click(screen.getByRole('button', { name: /create account/i }));
    expect(register).toHaveBeenCalledWith({ full_name: 'Asha Rao', email: 'asha@example.com', password: 'abcdef12' });
  });
});
