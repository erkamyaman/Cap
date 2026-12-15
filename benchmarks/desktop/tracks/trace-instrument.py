from pathlib import Path
p=Path("crates/audio/src/progressive.rs")
text=p.read_text()
needle='            let result =\n                Self::decode(path, &producer, &tx)'
assert text.count(needle)==1
p.write_text(text.replace(needle, '            eprintln!("decoder-start {label}");\n'+needle))
