#!/usr/bin/env python3
"""Offline Mid HgBitmapImage resource codec, distinct from type-2 video.

Exact Mid005_012_002 native evidence:
  resource predicate42F8E accepts11; converter4704E/470C8 selects union tag12;
  45AB8 copies dimensions;45C10 copies the byte vector;376DC retrieves type11;
  DCCF4 calls native RLE32 decoder1F0940. No transport or live-car operations.
"""
import struct

RESOURCE_TYPE = 11
VARIANT_TAG = 12
MAX_BYTES = 0x8514C


def encode_rle32(image, pixel_order='ABGR'):
    """Encode native RLE32; ABGR wire bytes decode to RGBA texture bytes.

    The earlier ARGB encoding decoded to BGRA and appeared red/blue swapped
    in the paired Mid consumer. Keep it explicit for reproducing those runs.
    The byte contract is native-decoder verified. Confirm colors in each
    paired-rendering test; no physical optical test is claimed here.
    """
    if pixel_order not in ('ABGR', 'ARGB'):
        raise ValueError('Expected ABGR or legacy ARGB wire pixel order')
    rgba = image.convert('RGBA').tobytes()
    pixels = [rgba[i + 3:i + 4] + (rgba[i:i + 3][::-1]
              if pixel_order == 'ABGR' else rgba[i:i + 3])
              for i in range(0, len(rgba), 4)]
    result = bytearray()
    i = 0
    while i < len(pixels):
        end = i + 1
        while end < min(i + 127, len(pixels)) and pixels[end] == pixels[i]:
            end += 1
        if end - i >= 2:
            result.append(0x80 | (end - i))
            result.extend(pixels[i])
            i = end
            continue
        end = i + 1
        while end < min(i + 127, len(pixels)):
            if end + 1 < len(pixels) and pixels[end] == pixels[end + 1]:
                break
            end += 1
        result.append(end - i)
        result.extend(b''.join(pixels[i:end]))
        i = end
    if len(result) > MAX_BYTES:
        raise ValueError('HgBitmap byte vector exceeds exact Mid native capacity')
    return bytes(result)


def descriptor(image, resource_id, handle=200, *, pixel_order='ABGR'):
    """Return full B006 method3 BODY, not a SOME/IP header.

    Caller must establish advertised ownership and exact accepted dimensions.
    The concrete consumer requires the dimensions to match its rectangle;
    upload admission alone does not prove selection or physical HUD rendering.
    """
    if type(resource_id) is not int or not 0 <= resource_id <= 0xffffffff:
        raise ValueError('Expected an owned u32 resource identifier')
    if type(handle) is not int or not 0 <= handle <= 0xffffffff:
        raise ValueError('Expected admitted u32 application handle')
    width, height = image.size
    if not 0 < width < 65536 or not 0 < height < 65536:
        raise ValueError('Expected positive u16 dimensions')
    encoded = encode_rle32(image, pixel_order=pixel_order)
    payload = struct.pack('>IBHHI', resource_id, RESOURCE_TYPE, width, height,
                          len(encoded)) + encoded
    return struct.pack('>IIBII', handle, resource_id, RESOURCE_TYPE,
                       len(payload), VARIANT_TAG) + payload


def decode_body(body):
    """Strict independent envelope readback used by the offline native check."""
    if len(body) < 30:
        raise ValueError('Truncated HgBitmap body')
    handle, rid, typ, size, tag = struct.unpack_from('>IIBII', body)
    inner, inner_type, width, height, length = struct.unpack_from('>IBHHI', body, 17)
    if (typ, tag, inner, inner_type) != (RESOURCE_TYPE, VARIANT_TAG, rid, typ):
        raise ValueError('Wrong type, tag or repeated identity')
    if size != len(body) - 17 or length != len(body) - 30 or length > MAX_BYTES:
        raise ValueError('Wrong byte-vector or union length')
    return handle, rid, width, height, body[30:]
