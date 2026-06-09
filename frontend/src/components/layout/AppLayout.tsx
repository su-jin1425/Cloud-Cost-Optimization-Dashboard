'use client';

import React from 'react';
import { Sidebar } from './Sidebar';
import { TopBar } from './TopBar';
import { usePathname } from 'next/navigation';

const pageTitles: Record<string, string> = {
  '/': 'Cost Overview',
  '/optimization': 'Optimization & Recommendations',
  '/forecasts': 'Cost Forecasting',
  '/kubernetes': 'Kubernetes Cost Visibility',
  '/accounts': 'Cloud Account Management',
};

interface AppLayoutProps {
  children: React.ReactNode;
}

export function AppLayout({ children }: AppLayoutProps) {
  const pathname = usePathname();
  const title = pageTitles[pathname] ?? 'Cloud Cost Platform';

  return (
    <div className="flex h-screen bg-slate-50 overflow-hidden">
      <Sidebar />
      <div className="flex flex-col flex-1 ml-64 overflow-hidden">
        <TopBar title={title} />
        <main className="flex-1 overflow-y-auto p-8">
          {children}
        </main>
      </div>
    </div>
  );
}
