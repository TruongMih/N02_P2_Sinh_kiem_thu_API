import { NavLink, Outlet } from "react-router-dom";
import { Activity, FileCode2, FlaskConical, LayoutDashboard, ListChecks, ChartNoAxesCombined } from "lucide-react";
const links = [
  ["/", "Tổng quan", LayoutDashboard],
  ["/openapi", "OpenAPI", FileCode2],
  ["/testcases", "Test Cases", ListChecks],
  ["/execution", "Thực thi", FlaskConical],
  ["/reports", "Báo cáo", ChartNoAxesCombined],
];
export default function Layout() {
  return <div className="shell"><aside className="sidebar"><div className="brand"><div className="brand-icon"><Activity size={21}/></div><div><b>API Testing Tool</b><small>N02 · P2 Project</small></div></div><div className="nav-label">WORKSPACE</div><nav>{links.map(([to,label,Icon])=><NavLink key={to} to={to} end={to==="/"} className={({isActive})=>isActive?"nav-item active":"nav-item"}><Icon size={18}/>{label}</NavLink>)}</nav><div className="sidebar-bottom"><span className="dot"/> Local environment</div></aside><main className="main"><header className="topbar"><span>API Testing Workspace</span><span className="local-pill">● Local</span></header><div className="content"><Outlet/></div></main></div>;
}