from pathlib import Path
src=Path('apps/desktop-gpui/src')
def part(s,a,b):
 i=s.index(a)
 return s[i:s.index(b,i)]
def code(dir='base',name='tray.rs'):
 return (Path(dir)/src/name).read_text()
lib=code(name='library.rs')
his=code(name='capture_history.rs')
s='''#![allow(dead_code)]
use std::path::{Path,PathBuf};
use std::time::Instant;
mod library {
 use super::*;
 use std::time::UNIX_EPOCH;
 fn thumbnail_cache_dir()->PathBuf { std::env::current_dir().unwrap().join("fixture-cache") }
'''
s+=part(lib,'const THUMBNAIL_WIDTH:','/// Cached thumbnails')
s+=part(lib,'pub(crate) fn source_version','    /// A shared-dir slot')
s+=part(lib,'    fn file(&self)','    pub fn load(&self)')
s+=part(lib,'    fn load_rgba(&self)','    /// Best effort')
s+='''}
pub fn seed(path:&Path,buf:&[u8]){
 let slot=CacheSlot::for_source(path).unwrap();
 std::fs::create_dir_all(&slot.dir).unwrap();
 std::fs::write(slot.file(),buf).unwrap();
}
'''
s+=part(lib,'pub fn thumbnail_rgba(path:', '    let bytes = std::fs::read(path).ok()?;')
s+='panic!("unseeded opaque source {:?}",path) } }\n'
s+=part(his,'#[derive(Clone, Copy, Debug, PartialEq, Eq)]\npub enum Kind','impl HistoryItem {')
for d in ['base','cap']:
 t=code(d)
 q=code(d,'tray/screenshots.rs')
 s+='mod '+d+' {use super::*;\n'
 s+=part(t,'const THUMBNAIL_SIZE:','#[cfg_attr(')
 s+=part(t,'pub fn cover_crop_geometry','/// `load_all_previous_items`')
 s+='pub mod screenshots {use super::*;\n'
 s+=part(q,'pub const RECENT_COUNT:', '\n')
 s+=part(q,'#[derive(Clone, Debug, PartialEq)]\npub struct RecentCapture','struct Recent(')
 if d=='cap':
  s+=part(q,'fn recent_icons(', 'struct NewDay {').replace('fn recent_icons(', 'pub fn recent_icons(',1)
  s+='#[cfg(test)] mod tests {use super::*;\n'+part(q,'    fn recent_item(name:', '    #[test]\n    fn three_sections_then_recent()')+'}\n'
 else:
  s+=part(q,'pub fn scan_recent()', 'struct NewDay {').replace('pub fn scan_recent()','pub fn recent_icons(items: Vec<HistoryItem>)').replace('capture_history::recent(RECENT_COUNT)','items')
 s+='}}\n'
s+=Path('bench.rs').read_text()
Path('harness/src/main.rs').write_text(s)
