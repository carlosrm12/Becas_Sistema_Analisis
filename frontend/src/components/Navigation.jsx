import React from "react";
import { Link } from "react-router-dom";
import {
  FiHome,
  FiCalendar,
  FiUsers,
  FiMap,
  FiRefreshCw,
  FiMenu,
  FiX,
} from "react-icons/fi";
import "./Navigation.css";

function Navigation({ isOpen, onToggle, currentPeriod }) {
  const menuItems = [
    { icon: FiHome, label: "Dashboard", path: "/" },
    { icon: FiCalendar, label: "Crear Período", path: "/period-setup" },
    {
      icon: FiUsers,
      label: "Gestionar Padrón",
      path: "/roster",
      requiresPeriod: true,
    },
    {
      icon: FiMap,
      label: "Mapear Variables",
      path: "/variables",
      requiresPeriod: true,
    },
    {
      icon: FiRefreshCw,
      label: "Sincronizar",
      path: "/sync",
      requiresPeriod: true,
    },
  ];

  return (
    <nav className={`sidebar ${isOpen ? "open" : "closed"}`}>
      <div className="sidebar-header">
        <button className="toggle-btn" onClick={onToggle}>
          {isOpen ? <FiX size={24} /> : <FiMenu size={24} />}
        </button>
        {isOpen && (
          <div className="logo-section">
            <div className="logo-icon">📊</div>
            <h2 className="logo-text">SAIB</h2>
          </div>
        )}
      </div>

      <div className="sidebar-content">
        {isOpen && currentPeriod && (
          <div className="current-period">
            <p className="period-label">Período Activo</p>
            <p className="period-name">{currentPeriod.period_name}</p>
          </div>
        )}

        <nav className="menu">
          {menuItems.map((item) => {
            const Icon = item.icon;
            const disabled = item.requiresPeriod && !currentPeriod;

            return (
              <Link
                key={item.path}
                to={item.path}
                className={`menu-item ${disabled ? "disabled" : ""}`}
                onClick={(e) => disabled && e.preventDefault()}
                title={item.label}
              >
                <Icon size={20} className="menu-icon" />
                {isOpen && <span className="menu-label">{item.label}</span>}
              </Link>
            );
          })}
        </nav>
      </div>

      <div className="sidebar-footer">
        {isOpen && (
          <div className="footer-info">
            <p className="footer-text">Ecuador 🇪🇨</p>
            <p className="footer-text small">LOPDP Compliant</p>
          </div>
        )}
      </div>
    </nav>
  );
}

export default Navigation;
