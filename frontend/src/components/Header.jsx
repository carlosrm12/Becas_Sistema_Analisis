import React from "react";
import "./Header.css";

function Header({ title }) {
  return (
    <header className="header">
      <div className="header-content">
        <h1 className="header-title">{title}</h1>
        <div className="header-info">
          <span className="version">v1.0-MVP</span>
          <span className="status">En Desarrollo</span>
        </div>
      </div>
    </header>
  );
}

export default Header;
