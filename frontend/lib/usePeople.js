"use client";

import { useUser } from "../components/Session";
import { useApi } from "./useApi";

/** The people in the organization, for choosing an owner or tester.
 *
 * const { people, nameOf } = usePeople();
 */
export function usePeople() {
  const { user, can } = useUser();
  const { data: people = [], loading } = useApi(can("view", "user") ? "/users" : null);

  function nameOf(id) {
    if (id === user.id) return "You";
    if (loading) return "";
    const person = people.find((p) => p.id === id);
    // A Business User cannot see the list of people.
    return person ? fullName(person) : "Someone else";
  }

  return { people, nameOf };
}

export function fullName(person) {
  return `${person.first_name} ${person.last_name}`.trim() || person.username;
}
