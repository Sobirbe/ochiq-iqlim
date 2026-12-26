// Phase 1 formatting tests (all locales): positive never renders zero.
const cases = [[0.0081,2,"<0.01"],[0.0361,2,"0.04"],[1.2930,2,"1.29"],[0,2,"0"],[-0.0081,2,">-0.01"],[null,2,"—"]];
function fmtNum(v,p){ if(v==null||Number.isNaN(v))return"—"; if(v===0)return"0";
 const step=10**-p; const nf=new Intl.NumberFormat("en-GB",{minimumFractionDigits:p,maximumFractionDigits:p});
 if(Math.abs(v)<step)return(v>0?"<":">-")+nf.format(step); return nf.format(v); }
let fail=0;
for(const [v,p,want] of cases){ const got=fmtNum(v,p);
 if(got!==want){console.error(v,got,"!=",want);fail++;} }
for(const loc of ["uz-Latn-UZ","uz-Cyrl-UZ","kaa","ru-RU","en-GB"]){
 const s=new Intl.NumberFormat(loc,{minimumFractionDigits:2,maximumFractionDigits:2}).format(0.0361);
 if(parseFloat(s.replace(",","."))===0){console.error(loc,s);fail++;} }
console.log(fail?fail+" FAIL":"formatting tests OK"); process.exit(fail?1:0);
