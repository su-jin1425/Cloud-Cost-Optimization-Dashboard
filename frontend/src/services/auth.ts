import { api } from './api';
import { User } from '@/types';

export async function login(
  email: string,
  password: string
): Promise<{ access_token: string; token_type: string }> {
  const params = new URLSearchParams();
  params.append('username', email);
  params.append('password', password);

  const response = await api.post('/auth/login', params, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  });
  return response.data;
}

export async function getMe(): Promise<User> {
  const response = await api.get('/auth/me');
  return response.data;
}

export async function register(data: {
  name: string;
  email: string;
  password: string;
  role?: string;
}): Promise<User> {
  const response = await api.post('/auth/register', data);
  return response.data;
}
