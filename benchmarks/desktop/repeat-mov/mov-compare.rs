use cap_export::{ExporterBase, make_cursor_only_project, mov::MovExportSettings};
use cap_project::{ProjectConfiguration, XY};
use std::{
    path::PathBuf,
    sync::{
        Arc,
        atomic::{AtomicU32, Ordering},
    },
    time::Instant,
};
#[tokio::main]
async fn main() {
    let a: Vec<String> = std::env::args().collect();
    let dir = PathBuf::from(&a[1]).canonicalize().unwrap();
    let width: u32 = a[2].parse().unwrap();
    let cancel: u32 = a[3].parse().unwrap();
    let out = std::env::current_dir().unwrap().join(&a[4]);
    let mut cfg = ProjectConfiguration::default();
    cfg.cursor.raw = true;
    cfg.cursor.use_svg = false;
    cfg.cursor.motion_blur = 0.0;
    cfg.cursor.rotation_amount = 0.0;
    cfg.cursor.hide_when_idle = false;
    cfg.cursor.size = 125;
    cfg.cursor.hide = false;
    cfg.camera.hide = true;
    cfg.background.padding = 0.0;
    cfg.timeline=Some(serde_json::from_value(serde_json::json!({"segments":[{"recordingSegment":0,"start":0.0,"end":4.0,"timescale":1.0}],"zoomSegments":[]})).unwrap());
    let total = Instant::now();
    let base = ExporterBase::builder(dir)
        .with_config(make_cursor_only_project(cfg))
        .with_output_path(out.clone())
        .build_video_only()
        .await
        .unwrap();
    let setup = total.elapsed();
    let settings = MovExportSettings {
        fps: 30,
        resolution_base: XY::new(width, width * 9 / 16),
        cursor_only: true,
    };
    let count = Arc::new(AtomicU32::new(0));
    let frames = count.clone();
    let now = Instant::now();
    let result = settings
        .export(base, move |i| {
            assert_eq!(frames.fetch_add(1, Ordering::Relaxed), i);
            i != cancel
        })
        .await;
    let secs = now.elapsed().as_secs_f64();
    let frames = count.load(Ordering::Relaxed);
    if cancel < 120 {
        assert!(result.unwrap_err().to_lowercase().contains("cancel"));
        assert_eq!(frames, cancel + 1);
        assert!(!out.exists())
    } else {
        assert_eq!(result.unwrap(), out);
        assert_eq!(frames, 120);
    }
    println!("MOVSTATS {:.8} {:.8} {frames}", setup.as_secs_f64(), secs);
}
