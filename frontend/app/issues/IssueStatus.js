export default function IssueStatus({ status }) {
  return status === "closed" ? (
    <span className="status-badge completed">Closed</span>
  ) : (
    <span className="status-badge in-progress">Open</span>
  );
}
