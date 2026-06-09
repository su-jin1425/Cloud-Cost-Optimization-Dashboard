'use client';

import { useStore } from '@/store';
import { Badge } from '@/components/ui/Badge';

interface TopBarProps {
  title: string;
}

const roleVariant: Record<string, 'success' | 'info' | 'warning' | 'neutral'> = {
  Admin: 'danger' as any,
  'FinOps Engineer': 'info',
  'Cloud Engineer': 'success',
  Viewer: 'neutral',
};

export function TopBar({ title }: TopBarProps) {
  const { user } = useStore();

  return (
    <header className="h-16 bg-white border-b border-slate-200 flex items-center justify-between px-8 flex-shrink-0">
      <h2 className="text-lg font-semibold text-slate-800">{title}</h2>
      {user && (
        <div className="flex items-center gap-3">
          <Badge
            label={user.role}
            variant={roleVariant[user.role] ?? 'neutral'}
          />
          <div className="text-right">
            <p className="text-sm font-medium text-slate-800">{user.name}</p>
            <p className="text-xs text-slate-400">{user.email}</p>
          </div>
          <div className="w-8 h-8 rounded-full bg-indigo-600 flex items-center justify-center text-white text-sm font-bold">
            {user.name.charAt(0).toUpperCase()}
          </div>
        </div>
      )}
    </header>
  );
}
