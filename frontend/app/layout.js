import { Suspense } from "react";

import Session from "../components/Session";
import "./globals.css";

export const metadata = {
  title: "openGRC | Audit Management",
  description: "AI-assisted internal audit management platform.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-full flex flex-col">
        {/* Pages such as /projects/[id] do not build without this Suspense. */}
        <Suspense>
          <Session>{children}</Session>
        </Suspense>
      </body>
    </html>
  );
}
