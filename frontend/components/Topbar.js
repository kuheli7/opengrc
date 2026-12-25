export default function Topbar({ onMenuClick }) {
  return (
    <header className="topbar">
      <div className="topbar-left">
        <button
          className="menu-button"
          onClick={onMenuClick}
          aria-label="Open navigation menu"
        >
          ☰
        </button>

        <div className="breadcrumb">
          Workspace <span>/</span> Dashboard
        </div>
      </div>

      <div className="topbar-right">
        <button className="icon-button" aria-label="Notifications">
          ♧
          <span className="notification-dot"></span>
        </button>

        <div className="topbar-divider"></div>

        <div className="user-profile">
          <div className="user-avatar">HM</div>

          <div className="user-details">
            <span className="user-name">Auditor</span>
            <span className="user-role">Audit Team</span>
          </div>

          <span className="profile-arrow">⌄</span>
        </div>
      </div>
    </header>
  );
}