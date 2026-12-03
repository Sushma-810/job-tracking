import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext.jsx';
import Login from '../pages/Login.jsx';

const renderLogin = (login = vi.fn()) =>
  render(
    <AuthContext.Provider value={{ login, isAuthenticated: false, loading: false }}>
      <MemoryRouter><Login /></MemoryRouter>
    </AuthContext.Provider>
  );

describe('Login page', () => {
  it('shows validation errors and does not call login', async () => {
    const login = vi.fn();
    renderLogin(login);
    await userEvent.click(screen.getByRole('button', { name: /log in/i }));
    expect(screen.getByText('Email is required.')).toBeInTheDocument();
    expect(screen.getByText('Password is required.')).toBeInTheDocument();
    expect(login).not.toHaveBeenCalled();
  });

  it('calls login with trimmed email when valid', async () => {
    const login = vi.fn().mockResolvedValue({});
    renderLogin(login);
    await userEvent.type(screen.getByLabelText('Email'), ' me@example.com ');
    await userEvent.type(screen.getByLabelText('Password'), 'secret123');
    await userEvent.click(screen.getByRole('button', { name: /log in/i }));
    expect(login).toHaveBeenCalledWith({ email: 'me@example.com', password: 'secret123' });
  });

  it('shows a server error when login fails', async () => {
    const login = vi.fn().mockRejectedValue({ response: { status: 401, data: { detail: 'Invalid credentials' } } });
    renderLogin(login);
    await userEvent.type(screen.getByLabelText('Email'), 'me@example.com');
    await userEvent.type(screen.getByLabelText('Password'), 'wrong');
    await userEvent.click(screen.getByRole('button', { name: /log in/i }));
    expect(await screen.findByText('Invalid credentials')).toBeInTheDocument();
  });
});
