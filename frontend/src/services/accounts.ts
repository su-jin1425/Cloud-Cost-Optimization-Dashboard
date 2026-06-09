import { api } from './api';
import { CloudAccount } from '@/types';

export async function listAccounts(): Promise<CloudAccount[]> {
  const response = await api.get('/cloud/accounts');
  return response.data;
}

export async function createAccount(data: {
  provider: string;
  account_name: string;
  account_identifier: string;
}): Promise<CloudAccount> {
  const response = await api.post('/cloud/accounts', data);
  return response.data;
}

export async function deleteAccount(id: number): Promise<void> {
  await api.delete(`/cloud/accounts/${id}`);
}
