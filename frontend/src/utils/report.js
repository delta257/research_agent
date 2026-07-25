import DOMPurify from "dompurify";

const ALLOWED_TAGS = [
  "h1", "h2", "h3", "p", "ul", "ol", "li",
  "table", "thead", "tbody", "tr", "th", "td",
  "strong", "em", "a", "blockquote", "section",
];

const ALLOWED_ATTR = ["href", "target", "rel", "class"];

export function stripTags(html) {
  return html.replace(/<[^>]+>/g, "").trim();
}

export function parseReportTitle(html) {
  const match = html.match(/<h1[^>]*>([\s\S]*?)<\/h1>/i);
  if (match) {
    const title = stripTags(match[1]).trim();
    if (title) return title;
  }
  return "研究报告";
}

export function sanitizeReportHtml(html) {
  return DOMPurify.sanitize(html, {
    ALLOWED_TAGS,
    ALLOWED_ATTR,
    ADD_ATTR: ["target"],
  });
}

/** Remove first h1 — title is shown in the fixed panel header. */
export function stripLeadingH1(html) {
  return html.replace(/<h1[^>]*>[\s\S]*?<\/h1>\s*/i, "");
}

export function sanitizeReportBodyHtml(html) {
  return stripLeadingH1(sanitizeReportHtml(html));
}

export function createReportId() {
  return `r-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}
