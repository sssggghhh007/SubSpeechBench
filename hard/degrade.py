"""Deterministic, geometry-preserving video impairments for Hard v1."""

SLOT = 45
PHASES = ("low-bitrate", "analog-tv", "washed-out", "mixed")


def _during(*phases: int) -> str:
    cycle = SLOT * len(PHASES)
    slot = f"floor(mod(t,{cycle})/{SLOT})"
    predicate = "+".join(f"eq({slot},{phase})" for phase in phases)
    return f":enable='{predicate}'"


def filters(width: int, height: int, seed: int) -> list[str]:
    """Return a comma-joinable FFmpeg ``-vf`` chain for one video stream.

    The cycle is keyed to input PTS in seconds (phase 0 begins at PTS 0).
    The chain scales to even dimensions without cropping, uses progressive
    scanline/ghosting effects rather than dropping or weaving frames, and does
    not alter audio, video PTS or frame count. Noise uses an explicit seed.
    """
    if width < 2 or height < 2:
        raise ValueError("video width and height must both be at least 2")

    out_height = min(height, 900) // 2 * 2
    # Round proportionally to the nearest even width, without upsampling.
    out_width = max(2, min(width // 2, (width * out_height + height) // (2 * height)) * 2)
    chain = []
    if (out_width, out_height) != (width, height):
        chain.append(f"scale={out_width}:{out_height}:flags=bilinear")
    chain.append("format=yuv420p")

    reencode = _during(0, 3)
    analog = _during(1, 3)
    washed = _during(2)
    mixed = _during(3)
    coarse_chroma = _during(2, 3)

    # Effects scale with the output raster so low-resolution captions survive.
    large = out_height >= 600
    radius = 2 if large else 1
    chroma_radius = min(radius + 1, min(out_width, out_height) // 4)
    shift = (3 if large else 2) * (-1 if seed & 1 else 1)
    block_w, block_h = (16, 12) if large else (10, 8)
    scan_step = 6 if large else 4
    noise_seed = seed & 0x7FFFFFFF

    chain.extend([
        # Shared short trail: disabling tmix via enable can repeat the prior
        # PTS in passthrough mode. Keep it on, with the current frame dominant.
        "tmix=frames=2:weights='1 5'",
        f"boxblur=lr={radius}:lp=1:cr={chroma_radius}:cp=1" + reencode,
        f"chromashift=cbh={shift}:crh={-shift}:edge=smear" + reencode,
        "eq=contrast=0.66:brightness=0.062:saturation=0.66:gamma=0.94" + washed,
        "eq=contrast=0.76:brightness=-0.045:saturation=0.76:gamma=0.96" + mixed,
        # Coarse chroma blocks and luma quantization approximate compression.
        f"pixelize=w={block_w}:h={block_h}:planes=6" + coarse_chroma,
        "lutyuv=y='floor((val+3)/7)*7'" + _during(0, 2, 3),
        # The vertical grid line is placed outside the picture.
        f"drawgrid=x=-2:w=iw*2:h={scan_step}:t=1:c=black@0.22" + analog,
        f"noise=c0s=26:c1s=16:c2s=16:allf=t+u:all_seed={noise_seed}" + analog,
    ])
    return chain
