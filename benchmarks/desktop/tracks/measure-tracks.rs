use cap_export::tracks::{TrackExportSettings, TrackKind, export_tracks};
use std::{
    path::PathBuf,
    sync::{
        Arc,
        atomic::{AtomicBool, Ordering},
    },
    time::Instant,
};
/// CPU seconds used and peak resident bytes so far.
#[cfg(unix)]
fn usage() -> (f64, u64) {
    let mut usage = std::mem::MaybeUninit::<libc::rusage>::zeroed();
    unsafe { libc::getrusage(libc::RUSAGE_SELF, usage.as_mut_ptr()) };
    let usage = unsafe { usage.assume_init() };
    let secs = |time: libc::timeval| time.tv_sec as f64 + time.tv_usec as f64 / 1_000_000.0;
    #[cfg(target_os = "macos")]
    let peak = usage.ru_maxrss as u64;
    #[cfg(not(target_os = "macos"))]
    let peak = usage.ru_maxrss as u64 * 1024;
    (secs(usage.ru_utime) + secs(usage.ru_stime), peak)
}

#[cfg(not(unix))]
fn usage() -> (f64, u64) {
    (0.0, 0)
}

fn main() -> anyhow::Result<()> {
    let mut args = std::env::args().skip(1);
    let project = PathBuf::from(args.next().unwrap());
    let output = PathBuf::from(args.next().unwrap());
    let tracks = args
        .next()
        .unwrap()
        .split(',')
        .map(|n| TrackKind::from_slug(n).unwrap())
        .collect();
    let settings = TrackExportSettings {
        tracks,
        fps: 30,
        force_ffmpeg_decoder: false,
    };
    let runtime = tokio::runtime::Builder::new_multi_thread()
        .worker_threads(2)
        .thread_stack_size(16 * 1024 * 1024)
        .enable_all()
        .build()?;
    let cancel = Arc::new(AtomicBool::new(false));
    let stop = args
        .next()
        .and_then(|n| n.parse::<u64>().ok())
        .unwrap_or(u64::MAX);
    let mut done = 0;
    let mut total = 0;
    let cpu = usage().0;
    let t = Instant::now();
    let result = runtime.block_on(export_tracks(
        project,
        None,
        settings,
        output,
        cancel.clone(),
        |p| {
            assert!(p.done >= done);
            done = p.done;
            total = p.total;
            if done >= stop {
                cancel.store(true, Ordering::Relaxed);
            }
        },
    ));
    let wall = t.elapsed().as_secs_f64();
    let (end, peak) = usage();
    let files = match result {
        Ok(paths) => {
            assert!(done == total && done > 0);
            paths.len()
        }
        Err(cap_export::tracks::TrackExportError::Cancelled) if stop <= done => 0,
        Err(e) => anyhow::bail!("{e}"),
    };
    println!(
        "{}",
        serde_json::json!({"wall":wall,"cpu":end-cpu,"rss":peak as f64/1048576.,"done":done,"total":total,"files":files})
    );
    Ok(())
}
