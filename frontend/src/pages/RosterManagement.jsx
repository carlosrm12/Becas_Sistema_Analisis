import React, { useState, useEffect } from "react";
import { rosterAPI } from "../api";
import "./RosterManagement.css";
import { FiUpload, FiDownload, FiTrash2 } from "react-icons/fi";

function RosterManagement({ period }) {
  const [roster, setRoster] = useState([]);
  const [count, setCount] = useState(0);
  const [loading, setLoading] = useState(false);
  const [file, setFile] = useState(null);

  useEffect(() => {
    if (period) {
      loadRoster();
    }
  }, [period]);

  const loadRoster = async () => {
    try {
      const [rosterRes, countRes] = await Promise.all([
        rosterAPI.getRoster(period.id),
        rosterAPI.getRosterCount(period.id),
      ]);
      setRoster(rosterRes.data);
      setCount(countRes.data.total_students);
    } catch (error) {
      console.error("Error cargando padrón:", error);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      alert("Selecciona un archivo");
      return;
    }

    setLoading(true);
    try {
      const res = await rosterAPI.uploadRoster(period.id, file);
      alert(res.data.message);
      setFile(null);
      loadRoster();
    } catch (error) {
      alert("Error cargando padrón: " + error.response?.data?.detail);
    } finally {
      setLoading(false);
    }
  };

  const handleClear = async () => {
    if (window.confirm("¿Eliminar todo el padrón?")) {
      try {
        await rosterAPI.clearRoster(period.id);
        setRoster([]);
        setCount(0);
        alert("Padrón limpiado");
      } catch (error) {
        alert("Error limpiando padrón");
      }
    }
  };

  if (!period) {
    return (
      <div className="roster-management empty">
        Selecciona un período primero
      </div>
    );
  }

  return (
    <div className="roster-management">
      <h2>Gestionar Padrón Oficial - {period.period_name}</h2>

      {/* Upload Section */}
      <div className="upload-section">
        <h3>Cargar Padrón</h3>
        <div className="upload-area">
          <input
            type="file"
            accept=".csv,.xlsx,.xls"
            onChange={(e) => setFile(e.target.files[0])}
            id="file-input"
          />
          <label htmlFor="file-input" className="upload-label">
            <FiUpload size={24} />
            <span>Selecciona archivo CSV o Excel</span>
          </label>
          {file && <p className="file-name">{file.name}</p>}
          <button
            onClick={handleUpload}
            disabled={loading || !file}
            className="btn-upload"
          >
            {loading ? "Cargando..." : "Cargar Padrón"}
          </button>
        </div>
        <p className="help-text">
          Formato esperado: student_email, student_id_number (opcional),
          full_name, faculty, scholarship_type
        </p>
      </div>

      {/* Stats */}
      <div className="stats-box">
        <p>
          <strong>Total de estudiantes en padrón:</strong> {count}
        </p>
      </div>

      {/* Roster Table */}
      <div className="roster-table-section">
        <div className="section-header">
          <h3>Estudiantes Becados</h3>
          <button onClick={handleClear} className="btn-danger">
            <FiTrash2 size={16} /> Limpiar Padrón
          </button>
        </div>

        {roster.length === 0 ? (
          <p className="empty">No hay estudiantes en el padrón</p>
        ) : (
          <table className="roster-table">
            <thead>
              <tr>
                <th>Email</th>
                <th>ID</th>
                <th>Nombre</th>
                <th>Facultad</th>
                <th>Tipo de Beca</th>
                <th>Estado</th>
              </tr>
            </thead>
            <tbody>
              {roster.slice(0, 50).map((item) => (
                <tr key={item.id}>
                  <td>{item.student_email}</td>
                  <td>{item.student_id_number || "-"}</td>
                  <td>{item.full_name || "-"}</td>
                  <td>{item.faculty || "-"}</td>
                  <td>{item.scholarship_type || "-"}</td>
                  <td>
                    <span
                      className={`status ${item.is_valid ? "valid" : "invalid"}`}
                    >
                      {item.is_valid ? "✓" : "✗"}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {roster.length > 50 && (
          <p className="info">Mostrando 50 de {roster.length} registros</p>
        )}
      </div>
    </div>
  );
}

export default RosterManagement;
