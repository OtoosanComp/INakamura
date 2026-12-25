import { Component, type ReactNode } from 'react';

interface State {
  error: Error | null;
}

/** Si algo falla, muestra un aviso con opción de recargar (en vez de una pantalla en blanco). Los datos no se pierden. */
export class ErrorBoundary extends Component<{ children: ReactNode }, State> {
  state: State = { error: null };

  static getDerivedStateFromError(error: Error): State {
    return { error };
  }

  render() {
    if (!this.state.error) return this.props.children;
    return (
      <div className="onboarding">
        <div className="ob-hero">
          <h1>Algo salió mal</h1>
          <p>Tus productos y ventas siguen guardados. Toca para volver a abrir la app.</p>
        </div>
        <button className="btn primary big" onClick={() => location.reload()}>
          Volver a abrir
        </button>
        <p className="field-hint" style={{ wordBreak: 'break-all', marginTop: 16 }}>
          Si se repite, manda una captura: {String(this.state.error.message || this.state.error)} · {navigator.userAgent}
        </p>
      </div>
    );
  }
}
