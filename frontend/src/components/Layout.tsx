import { Outlet, NavLink } from "react-router-dom";
import { Activity, LayoutDashboard, PlusCircle } from "lucide-react";

const links = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/interaction", label: "Log Interaction", icon: PlusCircle },
];

export default function Layout() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <aside className="fixed inset-y-0 left-0 hidden w-72 flex-col border-r border-white/10 bg-slate-900/80 px-6 py-8 backdrop-blur xl:flex">
        <div className="mb-10 flex items-center gap-3">
          <div className="rounded-2xl bg-blue-500/15 p-3 text-blue-400">
            <Activity size={22} />
          </div>
          <div>
            <p className="text-lg font-semibold">Amrutam Telemedicine</p>
            <p className="text-sm text-slate-400">HCP Interaction Suite</p>
          </div>
        </div>
        <nav className="space-y-2">
          {links.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-2xl px-4 py-3 text-sm font-medium transition ${
                  isActive
                    ? "bg-blue-500/15 text-blue-300"
                    : "text-slate-400 hover:bg-slate-800 hover:text-white"
                }`
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <main className="ml-0 xl:ml-72">
        <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
