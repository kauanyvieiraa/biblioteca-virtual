$(function(){
  $('.js-confirm').on('click',function(e){if(!confirm('Confirma esta ação?')) e.preventDefault();});
  $('[data-mask="isbn"]').on('input',function(){this.value=this.value.replace(/[^0-9Xx-]/g,'').slice(0,17);});
  $('form').on('submit',function(){ $(this).find('button[type="submit"], button:not([type])').prop('disabled',true).each(function(){ $(this).data('old',$(this).text()).text('Processando...'); }); });
});
