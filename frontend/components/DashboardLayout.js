"use client";

import { useState } from "react";
import Sidebar from "./Sidebar";
import Topbar from "./Topbar";

export default function DashboardLayout({ children }) {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  return (
    <div className={`app-wrapper ${isMobileMenuOpen ? "mobile-menu-open" : ""}`}>
      <Sidebar
        isOpen={isMobileMenuOpen}
        onClose={() => setIsMobileMenuOpen(false)}
      />

      {isMobileMenuOpen && (
        <button
          className="sidebar-backdrop"
          onClick={() => setIsMobileMenuOpen(false)}
          aria-label="Close navigation menu"
        />
      )}

      <main className="main-content">
        <Topbar onMenuClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)} />

        <section className="page-content">
          {children}
        </section>
      </main>
    </div>
  );
}