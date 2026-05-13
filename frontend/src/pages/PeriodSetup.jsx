import React, { useState, useEffect } from "react";
import { periodAPI } from "../api";
import "./PeriodSetup.css";
import { FiPlus, FiTrash2 } from "react-icons/fi";

function PeriodSetup({ onPeriodSelect }) {
  const [periods, setPeriods] = useState([]);
  const [formData, setFormData] = useState({
    period_name: "",
    academic_semester: "",
  });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    loadPeriods();
  }, []);

  const loadPeriods = async () => {
    try {
      const res = await periodAPI.listPeriods();
      setPeriods(res.data);
    } catch (error) {
      console.error("Error cargando períodos:", error);
    }
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await periodAPI.createPeriod({
        period_name: formData.period_name,
        academic_semester: formData.academic_semester,
      });
      setPeriods([...periods, res.data]);
      onPeriodSelect(res.data);
      setFormData({ period_name: "", academic_semester: "" });
      alert("Período creado exitosamente");
    } catch (error) {
      alert("Error creando período: " + error.response?.data?.detail);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (periodId) => {
    if (window.confirm("¿Eliminar este período y todos sus datos?")) {
      try {
        await periodAPI.deletePeriod(periodId);
        setPeriods(periods.filter((p) => p.id !== periodId));
        alert("Período eliminado");
      } catch (error) {
        alert("Error eliminando período");
      }
    }
  };

  return (
    <div className="period-setup">
      <h2>Crear Nuevo Período de Evaluación</h2>

      <form className="period-form" onSubmit={handleCreate}>
        <div className="form-group">
          <label>Nombre del Período</label>
          <input
            type="text"
            value={formData.period_name}
            onChange={(e) =>
              setFormData({ ...formData, period_name: e.target.value })
            }
            placeholder="ej: Semestre 2026-1"
            required
          />
        </div>

        <div className="form-group">
          <label>Semestre Académico</label>
          <input
            type="text"
            value={formData.academic_semester}
            onChange={(e) =>
              setFormData({ ...formData, academic_semester: e.target.value })
            }
            placeholder="ej: Primer Semestre"
            required
          />
        </div>

        <button type="submit" disabled={loading} className="btn-primary">
          <FiPlus size={18} /> {loading ? "Creando..." : "Crear Período"}
        </button>
      </form>

      <div className="periods-list-section">
        <h3>Períodos Existentes</h3>
        {periods.length === 0 ? (
          <p className="empty">No hay períodos aún</p>
        ) : (
          <table className="periods-table">
            <thead>
              <tr>
                <th>Nombre</th>
                <th>Semestre</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {periods.map((period) => (
                <tr key={period.id}>
                  <td>{period.period_name}</td>
                  <td>{period.academic_semester}</td>
                  <td>
                    <span
                      className={`badge ${period.is_active ? "active" : "inactive"}`}
                    >
                      {period.is_active ? "Activo" : "Inactivo"}
                    </span>
                  </td>
                  <td>
                    <button
                      className="btn-select"
                      onClick={() => onPeriodSelect(period)}
                    >
                      Seleccionar
                    </button>
                    <button
                      className="btn-delete"
                      onClick={() => handleDelete(period.id)}
                    >
                      <FiTrash2 size={16} />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

export default PeriodSetup;
