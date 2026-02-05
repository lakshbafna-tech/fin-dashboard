import { NextResponse } from "next/server";

export async function POST(req: Request) {
  const form = await req.formData();
  const file = form.get("file") as File;
  if (!file) return NextResponse.json({ error: "No file" }, { status: 400 });

  const fd = new FormData();
  fd.append("file", file);

  const res = await fetch("http://localhost:8000/parse", {
    method: "POST",
    body: fd,
  });

  const json = await res.json();
  return NextResponse.json(json, { status: res.status });
}
