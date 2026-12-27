import { useProject } from "../../components/Session";
import { useApi } from "../../lib/useApi";

export function useTests() {
  const { inProject } = useProject();
  const { data: controls = [] } = useApi(inProject("/controls"));
  const { data: tests = [] } = useApi(inProject("/tests"));

  return tests.map((test) => {
    const control = controls.find((c) => c.id === test.control_id);
    return { id: test.id, name: `${control?.title ?? "Control"} (${test.round})` };
  });
}