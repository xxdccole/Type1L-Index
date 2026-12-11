const React=require('react');
const mk=n=>(p)=>React.createElement('x-'+n.toLowerCase(),{'data-props':JSON.stringify(Object.fromEntries(Object.entries(p).filter(([k])=>k!=='children')))},p.children);
module.exports={Page:mk('Page'),Section:mk('Section'),Text:mk('Text'),Callout:mk('Callout'),Rows:mk('Rows'),LinkCards:mk('LinkCards'),Table:mk('Table'),TableOfContents:mk('TableOfContents'),Select:mk('Select'),useState:React.useState};
