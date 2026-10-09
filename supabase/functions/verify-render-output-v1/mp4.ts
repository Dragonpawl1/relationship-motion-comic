export type Mp4VideoTiming = {
  fps: number;
  durationSeconds: number;
  sampleCount: number;
  timescale: number;
};

type Box = { type: string; start: number; dataStart: number; end: number };

function uint32(view: DataView, offset: number): number {
  if (offset < 0 || offset + 4 > view.byteLength) throw new Error("MP4_TRUNCATED");
  return view.getUint32(offset, false);
}

function uint64(view: DataView, offset: number): number {
  if (offset < 0 || offset + 8 > view.byteLength) throw new Error("MP4_TRUNCATED");
  const value = view.getBigUint64(offset, false);
  if (value > BigInt(Number.MAX_SAFE_INTEGER)) throw new Error("MP4_INTEGER_TOO_LARGE");
  return Number(value);
}

function fourcc(bytes: Uint8Array, offset: number): string {
  if (offset < 0 || offset + 4 > bytes.byteLength) throw new Error("MP4_TRUNCATED");
  return String.fromCharCode(bytes[offset], bytes[offset + 1], bytes[offset + 2], bytes[offset + 3]);
}

function boxes(bytes: Uint8Array, start: number, end: number): Box[] {
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  const result: Box[] = [];
  let offset = start;
  while (offset + 8 <= end) {
    const size32 = uint32(view, offset);
    const type = fourcc(bytes, offset + 4);
    let headerSize = 8;
    let size = size32;
    if (size32 === 1) {
      size = uint64(view, offset + 8);
      headerSize = 16;
    } else if (size32 === 0) {
      size = end - offset;
    }
    if (size < headerSize || offset + size > end) throw new Error("MP4_BOX_INVALID");
    result.push({ type, start: offset, dataStart: offset + headerSize, end: offset + size });
    offset += size;
  }
  return result;
}

function child(bytes: Uint8Array, parent: Box, type: string): Box {
  const found = boxes(bytes, parent.dataStart, parent.end).find((entry) => entry.type === type);
  if (!found) throw new Error(`MP4_${type.toUpperCase()}_MISSING`);
  return found;
}

function handlerType(bytes: Uint8Array, mdia: Box): string {
  const hdlr = child(bytes, mdia, "hdlr");
  return fourcc(bytes, hdlr.dataStart + 8);
}

function mediaTimescale(bytes: Uint8Array, mdia: Box): number {
  const mdhd = child(bytes, mdia, "mdhd");
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  const version = bytes[mdhd.dataStart];
  const timescaleOffset = mdhd.dataStart + (version === 1 ? 20 : 12);
  const timescale = uint32(view, timescaleOffset);
  if (timescale <= 0) throw new Error("MP4_TIMESCALE_INVALID");
  return timescale;
}

function sampleTiming(bytes: Uint8Array, mdia: Box): { sampleCount: number; mediaUnits: number } {
  const stbl = child(bytes, child(bytes, mdia, "minf"), "stbl");
  const stts = child(bytes, stbl, "stts");
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  const entryCount = uint32(view, stts.dataStart + 4);
  if (entryCount < 1 || stts.dataStart + 8 + entryCount * 8 > stts.end) throw new Error("MP4_STTS_INVALID");
  let sampleCount = 0;
  let mediaUnits = 0;
  for (let index = 0; index < entryCount; index += 1) {
    const offset = stts.dataStart + 8 + index * 8;
    const count = uint32(view, offset);
    const delta = uint32(view, offset + 4);
    if (count < 1 || delta < 1) throw new Error("MP4_STTS_INVALID");
    sampleCount += count;
    mediaUnits += count * delta;
  }
  if (sampleCount < 1 || mediaUnits < 1) throw new Error("MP4_TIMING_INVALID");
  return { sampleCount, mediaUnits };
}

export function inspectMp4VideoTiming(input: ArrayBuffer | Uint8Array): Mp4VideoTiming {
  const bytes = input instanceof Uint8Array ? input : new Uint8Array(input);
  const root = boxes(bytes, 0, bytes.byteLength);
  const moov = root.find((entry) => entry.type === "moov");
  if (!moov) throw new Error("MP4_MOOV_MISSING");
  for (const trak of boxes(bytes, moov.dataStart, moov.end).filter((entry) => entry.type === "trak")) {
    const mdia = child(bytes, trak, "mdia");
    if (handlerType(bytes, mdia) !== "vide") continue;
    const timescale = mediaTimescale(bytes, mdia);
    const timing = sampleTiming(bytes, mdia);
    const durationSeconds = timing.mediaUnits / timescale;
    return {
      fps: timing.sampleCount / durationSeconds,
      durationSeconds,
      sampleCount: timing.sampleCount,
      timescale,
    };
  }
  throw new Error("MP4_VIDEO_TRACK_MISSING");
}

