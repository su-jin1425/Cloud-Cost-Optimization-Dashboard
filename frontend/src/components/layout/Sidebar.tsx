'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import {
  LayoutDashboard,
  ShieldAlert,
  TrendingUp,
  Server,
  Cloud,
  LogOut,
  Activity,
} from 'lucide-react';
import { useStore } from '@/store';

const navItems = [
  { href: '/', label: 'Overview', icon: LayoutDashboard },
  { href: '/optimization', label: 'Optimization', icon: ShieldAlert },
  { href: '/forecasts', label: 'Forecasts', icon: TrendingUp },
  { href: '/kubernetes', label: 'Kubernetes', icon: Server },
  { href: '/accounts', label: 'Accounts', icon: Cloud },
];

export function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const { logout, user } = useStore();

  function handleLogout() {
    logout();
    router.push('/login');
  }

  return (
    <aside className="fixed inset-y-0 left-0 w-64 bg-slate-900 flex flex-col z-30">
      <div className="flex items-center gap-3 px-6 py-5 border-b border-slate-800">
        <div className="p-1.5 bg-indigo-600 rounded-lg">
          <Activity className="w-5 h-5 text-white" />
        </div>
        <span className="text-white font-semibold text-sm leading-tight">
          Cloud Cost
          <br />
          <span className="text-slate-400 font-normal">Platform</span>
        </span>
      </div>

      <nav className="flex-1 px-4 py-6 space-y-1 overflow-y-auto">
        {navItems.map(({ href, label, icon: Icon }) => {
          const isActive =
            href === '/' ? pathname === '/' : pathname.startsWith(href);
          return (
            <Link
              key={href}
              href={href}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-indigo-600 text-white'
                  : 'text-slate-400 hover:text-white hover:bg-slate-800'
              }`}
            >
              <Icon className="w-4 h-4 flex-shrink-0" />
              {label}
            </Link>
          );
        })}
      </nav>

      <div className="px-4 py-4 border-t border-slate-800">
        {user && (
          <div className="px-3 py-2 mb-2">
            <p className="text-xs font-medium text-white truncate">{user.name}</p>
            <p className="text-xs text-slate-500 truncate">{user.role}</p>
          </div>
        )}
        <button
          onClick={handleLogout}
          className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
        >
          <LogOut className="w-4 h-4" />
          Sign Out
        </button>
      </div>
    </aside>
  );
}
