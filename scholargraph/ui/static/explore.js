"use strict";

const params = new URLSearchParams(location.search);
const heading = document.querySelector("#heading");
const statusLine = document.querySelector("#status");
const items = document.querySelector("#items");

function exploreLink(label, args) {
  const a = document.createElement("a");
  a.textContent = label;
  a.href = "/explore?" + new URLSearchParams(args);
  return a;
}

function addPaper(id, paper) {
  const article = document.createElement("article");
  article.className = "card";
  const h = document.createElement("h3");
  h.textContent = paper ? paper.title : id;
  const meta = document.createElement("p");
  meta.className = "meta";
  meta.textContent = paper ? [id, paper.year, paper.doi].filter(Boolean).join(" · ")
                           : id + " · OpenAlex chưa trả metadata cho ID này.";
  article.append(h, meta);
  if (paper && paper.abstract) {
    const details = document.createElement("details");
    const summary = document.createElement("summary");
    summary.textContent = "Tóm tắt";
    const p = document.createElement("p");
    p.textContent = paper.abstract;
    details.append(summary, p);
    article.append(details);
  }
  article.append(exploreLink("Xem tài liệu tham khảo", { work: id }));
  items.append(article);
}

async function readApi(url) {
  const response = await fetch(url);
  const data = await response.json();
  if (!response.ok || (data.errors && data.errors.length)) {
    throw new Error(data.errors?.[0]?.message || data.detail || ("HTTP " + response.status));
  }
  return data;
}

async function explore() {
  const work = params.get("work");
  const query = params.get("q")?.trim();
  if (!work && !query) return;
  statusLine.textContent = "Đang tra cứu…";
  if (work) {
    const offset = params.get("offset") || "0";
    const page = await readApi("/public/references/" + encodeURIComponent(work) + "?" + new URLSearchParams({offset}));
    heading.textContent = page.title;
    statusLine.textContent = page.unique_targets
      ? "Đang xem " + (page.offset + 1) + "–" + (page.offset + page.references.length) + " trong " + page.unique_targets + " bài được trích dẫn."
      : "OpenAlex trả về danh sách không có bài tham khảo khác.";
    statusLine.textContent += " Nguồn OpenAlex · " + page.retrieved_at;
    for (const ref of page.references) addPaper(ref.id, ref.metadata);
    if (page.next_offset !== null) {
      document.querySelector("#more").append(exploreLink("Trang tiếp theo", {work, offset: page.next_offset}));
    }
  } else {
    document.querySelector("[name=q]").value = query;
    heading.textContent = "Chọn bài xuất phát";
    const data = await readApi("/public/search?" + new URLSearchParams({q: query, sources: "openalex", top_k: 10, cap_per_source: 10}));
    const hits = data.snapshot.fusion.hits;
    statusLine.textContent = hits.length + " bài" + (data.cached ? " · từ bộ nhớ đệm" : " · OpenAlex");
    for (const hit of hits) {
      const r = hit.source_records.find(record => record.source === "openalex");
      addPaper(r.source_id, {title: r.title, year: r.publication_year, doi: r.doi, abstract: r.abstract});
    }
  }
}

explore().catch(error => {
  items.replaceChildren();
  statusLine.textContent = "Tra cứu thất bại. " + error.message;
});
