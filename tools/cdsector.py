# -*- coding: utf-8 -*-
"""Mode 2 Form 1 EDC / ECC generation (Neill Corlett's ECM algorithm)."""

ECC_F = [0] * 256
ECC_B = [0] * 256
EDC_LUT = [0] * 256
for i in range(256):
    j = (i << 1) ^ (0x11D if (i & 0x80) else 0)
    j &= 0xFF
    ECC_F[i] = j
    ECC_B[(i ^ j) & 0xFF] = i
    edc = i
    for _ in range(8):
        edc = (edc >> 1) ^ (0xD8018001 if (edc & 1) else 0)
    EDC_LUT[i] = edc


def edc_compute(edc, data):
    for b in data:
        edc = (edc >> 8) ^ EDC_LUT[(edc ^ b) & 0xFF]
    return edc & 0xFFFFFFFF


def _ecc_block(sec, base, major_count, minor_count, major_mult, minor_inc, dest):
    size = major_count * minor_count
    for major in range(major_count):
        index = (major >> 1) * major_mult + (major & 1)
        ecc_a = ecc_b = 0
        for _ in range(minor_count):
            temp = sec[base + index]
            index += minor_inc
            if index >= size:
                index -= size
            ecc_a ^= temp
            ecc_b ^= temp
            ecc_a = ECC_F[ecc_a]
        ecc_a = ECC_B[(ECC_F[ecc_a] ^ ecc_b) & 0xFF]
        sec[dest + major] = ecc_a & 0xFF
        sec[dest + major + major_count] = (ecc_a ^ ecc_b) & 0xFF


def fix_mode2_form1(sec):
    """sec: bytearray of 2352 bytes. Recomputes EDC and P/Q ECC in place."""
    edc = edc_compute(0, sec[0x10:0x10 + 0x808])
    sec[0x818] = edc & 0xFF
    sec[0x819] = (edc >> 8) & 0xFF
    sec[0x81A] = (edc >> 16) & 0xFF
    sec[0x81B] = (edc >> 24) & 0xFF
    saved = bytes(sec[0x0C:0x10])          # ECC is computed with a zeroed address
    sec[0x0C:0x10] = b'\0\0\0\0'
    _ecc_block(sec, 0x0C, 86, 24, 2, 86, 0x81C)
    _ecc_block(sec, 0x0C, 52, 43, 86, 88, 0x8C8)
    sec[0x0C:0x10] = saved
    return sec


# ---------------------------------------------------------------------------
# Mode 2 Form 2  (2324-byte user data, XA / streaming sectors)
# ---------------------------------------------------------------------------
# Sector layout (2352 bytes):
#   0x000..0x00B  sync  00 FF*10 00
#   0x00C..0x00E  address (min, sec, frame, BCD)
#   0x00F         mode  (= 0x02)
#   0x010..0x017  subheader: file, channel, submode, coding  (written TWICE)
#   0x018..0x92B  user data, 2324 bytes
#   0x92C..0x92F  EDC, 4 bytes little-endian
#   -- no P/Q ECC at all --
#
# Differences vs Form 1 that matter when patching:
#   * EDC span is 0x010..0x92B (2332 = 0x91C bytes: subheader + user data),
#     NOT 0x010..0x817 (0x808) as in Form 1.
#   * The address field (0x00C..0x00E) is INSIDE nothing here - Form 1 folds it
#     into the ECC (with the header zeroed); Form 2 does not use it at all.
#   * There is no ECC to regenerate, so a Form 2 patch only rewrites 4 bytes.
#   * The EDC is officially OPTIONAL for Form 2: a value of 0 means "no EDC"
#     and the drive skips the check.  Cross Tantei Monogatari (Disc 1) does
#     store a real EDC in every one of its 3366 Form 2 sectors (verified), so
#     regenerate it rather than zeroing it.

FORM2_EDC_LEN = 0x91C          # 8 (subheader) + 2324 (user data)


def sector_form(sec):
    """1 or 2 for a Mode 2 sector, 0 if it is not Mode 2."""
    if sec[0x0F] != 0x02:
        return 0
    return 2 if (sec[0x12] & 0x20) else 1


def fix_mode2_form2(sec, edc=True):
    """sec: bytearray of 2352 bytes.  Recomputes the Form 2 EDC in place.

    Form 2 has no ECC.  Pass edc=False to write EDC = 0 ("no EDC present"),
    which is legal but is NOT what this disc does."""
    v = edc_compute(0, sec[0x10:0x10 + FORM2_EDC_LEN]) if edc else 0
    sec[0x92C] = v & 0xFF
    sec[0x92D] = (v >> 8) & 0xFF
    sec[0x92E] = (v >> 16) & 0xFF
    sec[0x92F] = (v >> 24) & 0xFF
    return sec


def fix_sector(sec):
    """Dispatch on the sector's own subheader.  Returns the form actually used."""
    f = sector_form(sec)
    if f == 1:
        fix_mode2_form1(sec)
    elif f == 2:
        fix_mode2_form2(sec)
    return f


def user_data_span(sec):
    """(offset, length) of the user payload for this sector's form."""
    f = sector_form(sec)
    if f == 1:
        return 0x18, 2048
    if f == 2:
        return 0x18, 2324
    raise ValueError('not a Mode 2 sector')


def write_user_data(sec, payload):
    """Replace the user payload and regenerate whatever checks the form needs."""
    off, ln = user_data_span(sec)
    if len(payload) != ln:
        raise ValueError('payload must be exactly %d bytes for form %d'
                         % (ln, sector_form(sec)))
    sec[off:off + ln] = payload
    return fix_sector(sec)
