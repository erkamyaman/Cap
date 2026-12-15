use cap::screenshots::{recent_icons,RecentCapture};
use std::io::Cursor;
fn rows(path:&Path, noise:bool, opaque:bool)->Vec<HistoryItem>{
    (0u32..5).map(|i|{
        let name=if opaque{"opaque"}else if noise{"noise"}else{"ui"};
        let file=path.join(format!("{name}-{i}.png"));
        let mut state=184593u32+i;
        let img=image::RgbaImage::from_fn(3024,1964,|x,y|{
            let a=if x.min(3023-x).min(y.min(1963-y))<64{0}else{255};
            let q=(((x/7+i)*139 + y/14*293) % 137) as u8;
            if noise{
                state^=state<<13;state^=state>>17;state^=state<<5;
                let p=state.to_le_bytes();image::Rgba([p[0],p[1],p[2],a])
            }else{
                image::Rgba([q,255-q,57+i as u8,a])
            }
        });
        if opaque{
            let rgb=image::DynamicImage::ImageRgba8(img).into_rgb8();
            rgb.save(&file).unwrap();
            let mut jpeg=Cursor::new(Vec::new());
            image::imageops::thumbnail(&rgb,392,255).write_to(&mut jpeg,image::ImageFormat::Jpeg).unwrap();
            library::seed(&file,jpeg.get_ref());
        }else{img.save(&file).unwrap()}
        HistoryItem{kind:Kind::Screenshot,bundle:path.join(format!("{name}-{i}.cap")),created_millis: i as f64, thumbnail:Some(file.clone()),path:file,name:name.into()}
    }).collect()
}
type Output = Vec<(HistoryItem, Option<Vec<u8>>)>;
fn run(items:&[HistoryItem],prior:&[RecentCapture],new:bool)->(u128, Output){
    let input=items.to_vec();
    let start=Instant::now();
    if new{
        let prev=prior.to_vec();
        let out=recent_icons(input,&prev);
        drop(prev);
        let ns=start.elapsed().as_nanos();
        (ns,out.into_iter().map(|r|(r.item,r.thumbnail)).collect())
    }else{
        let out=base::screenshots::recent_icons(input);
        let ns=start.elapsed().as_nanos();
        (ns,out.into_iter().map(|r|(r.item,r.thumbnail)).collect())
    }
}
fn compare(tag:&str,items:&[HistoryItem],prior:&[RecentCapture],n:usize){
    for i in 0..=n{
      let first=i%2==0;
      let (a,old)=run(items,prior,first);
      let (b,new)=run(items,prior,!first);
      if i==0 {
         for (candidate,output) in [(first,&old),(!first,&new)]{
           let base=if candidate{"candidate"}else{"stock"};
           let dir=PathBuf::from(format!("{base}/{tag}"));
           std::fs::create_dir_all(&dir).unwrap();
           for (n,(_,icon)) in output.iter().enumerate(){
             std::fs::write(dir.join(format!("{n}.png")),icon.as_ref().unwrap()).unwrap();
           }
         }
      }
      assert_eq!(old,new);
      assert!(old.iter().all(|r|r.1.as_ref().is_some_and(|t|!t.is_empty())));
      let (stock,candidate)=if first{(b,a)}else{(a,b)};
      println!("{tag},{i},{first},{stock},{candidate},{}",old.len());
    }
}
fn main(){
 let cwd=std::env::current_dir().unwrap(); let root=tempfile::tempdir_in(&cwd).unwrap();
    assert!(!cwd.join("fixture-cache").exists(),"run in an empty working directory");
 let ui=rows(root.path(),false,false);
 let noise=rows(root.path(),true,false);
 let opaque=rows(root.path(),false,true);
 for file in [&ui,&noise,&opaque]{
   eprintln!("{} {} bytes",file[0].name,file[0].path.metadata().unwrap().len());
 }
 println!("case,pair,candidate_first,stock_ns,candidate_ns,matching_icons");
 for (label,v) in [("window",&ui),("noise",&noise),("opaque",&opaque)]{
    let prior=recent_icons(v[1..].to_vec(),&[]);
    compare(&format!("{label}_one_new"),&v[..4],&prior,8);
    compare(&format!("{label}_unchanged"),&v[1..],&prior,8);
    compare(&format!("{label}_cold"),&v[..4],&[],8);
 }
 
}
