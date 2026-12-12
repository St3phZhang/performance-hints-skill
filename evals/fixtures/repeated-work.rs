// A standalone review fixture. No benchmark results are implied.
fn expand(input: &[u8], out: &mut Vec<u16>) {
    out.clear();
    for &byte in input {
        out.push(u16::from(byte) * 3);
    }
}

pub fn summarize(records: &[Vec<u8>]) -> u64 {
    let mut checksum = 0u64;
    for record in records {
        let mut scratch = Vec::<u16>::new();
        expand(record, &mut scratch);
        checksum = checksum.wrapping_add(scratch.iter().map(|&v| u64::from(v)).sum::<u64>());
    }
    checksum
}
