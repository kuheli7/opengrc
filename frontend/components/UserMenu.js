"use client";

import { useUser } from "./Session";

/** Who is logged in. Click it to see the company and to log out.
 *
 * popover is built into the browser: it closes when you click outside or press Escape.
 */
export default function UserMenu() {
  const { user, logOut } = useUser();
  const name = `${user.first_name} ${user.last_name}`.trim() || user.username;
  const initials = name.split(/[\s_]+/).map((word) => word[0]).slice(0, 2).join("");
  const role = user.role.replaceAll("_", " ");

  return (
    <>
      <button
        popoverTarget="user-menu"
        aria-label={`${name}, your account`}
        className="user-profile min-h-11 rounded-lg px-2 py-1.5 text-left hover:bg-[var(--bg-hover)]"
      >
        <span className="user-avatar">{initials.toUpperCase()}</span>
        <span className="user-details">
          <span className="user-name max-w-48 truncate">{name}</span>
          <span className="user-role">{role}</span>
        </span>
        <Icon path="m6 9 6 6 6-6" />
      </button>

      <div
        id="user-menu"
        popover="auto"
        className="absolute inset-auto top-[68px] right-3 w-60 rounded-lg border border-[var(--border)] bg-[var(--bg-card)] p-2 text-[var(--text-primary)] shadow-xl md:right-8"
      >
        {/* On a phone the button shows only the initials, so the name goes here. */}
        <p className="truncate px-3 pt-2 font-semibold min-[481px]:hidden">{name}</p>
        <p className="user-role px-3 min-[481px]:hidden">{role}</p>
        <p className="truncate px-3 py-2 text-sm text-[var(--text-secondary)]">
          {user.organization.name}
        </p>
        <button
          onClick={logOut}
          className="flex min-h-11 w-full items-center gap-3 rounded-md px-3 text-sm hover:bg-[var(--bg-hover)]"
        >
          <Icon path="M10 4H5v16h5M15 8l4 4-4 4M19 12H9" />
          Log out
        </button>
      </div>
    </>
  );
}

function Icon({ path }) {
  return (
    <svg viewBox="0 0 24 24" className="size-4 shrink-0 fill-none stroke-current stroke-2" aria-hidden>
      <path d={path} strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
