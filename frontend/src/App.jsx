import React, { useState, useEffect } from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import "./App.css";

// Páginas
import Dashboard from "./pages/Dashboard";
import PeriodSetup from "./pages/PeriodSetup";
import RosterManagement from "./pages/RosterManagement";
import VariableMapping from "./pages/VariableMapping";
import SurveySync from "./pages/SurveySync";
import Navigation from "./components/Navigation";
import Header from "./components/Header";

function App() {
  const [currentPeriod, setCurrentPeriod] = useState(null);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  return (
    <Router>
      <div className="app-container">
        <Navigation
          isOpen={sidebarOpen}
          onToggle={() => setSidebarOpen(!sidebarOpen)}
          currentPeriod={currentPeriod}
        />
        <main
          className={`main-content ${sidebarOpen ? "sidebar-open" : "sidebar-closed"}`}
        >
          <Header title="SAIB - Sistema de Análisis de Impacto de Becas" />
          <div className="content-wrapper">
            <Routes>
              <Route
                path="/"
                element={<Dashboard currentPeriod={currentPeriod} />}
              />
              <Route
                path="/period-setup"
                element={<PeriodSetup onPeriodSelect={setCurrentPeriod} />}
              />
              <Route
                path="/roster"
                element={<RosterManagement period={currentPeriod} />}
              />
              <Route
                path="/variables"
                element={<VariableMapping period={currentPeriod} />}
              />
              <Route
                path="/sync"
                element={<SurveySync period={currentPeriod} />}
              />
            </Routes>
          </div>
        </main>
      </div>
    </Router>
  );
}

export default App;
