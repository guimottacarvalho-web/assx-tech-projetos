<?php
require_once __DIR__.'/security.php';
$nonce=securityHeaders(true);
$project=basename(dirname($_SERVER['SCRIPT_FILENAME']));
if(!in_array($project,['02-prospectflow','03-fincontrol'],true)){http_response_code(404);exit;}
$projectName=$project==='02-prospectflow'?'ProspectFlow':'FinControl';
date_default_timezone_set('America/Sao_Paulo');
ini_set('session.use_strict_mode','1');ini_set('session.use_only_cookies','1');
session_name($project==='02-prospectflow'?'ASSXCRM':'ASSXFIN');
session_set_cookie_params(['httponly'=>true,'samesite'=>'Lax','secure'=>getenv('ASSX_ENV')==='production'||(!empty($_SERVER['HTTPS'])&&$_SERVER['HTTPS']!=='off'),'path'=>'/'.$project.'/']);
session_start();
if(isset($_SESSION['user'])&&(time()-(int)($_SESSION['seen']??0)>1800||time()-(int)($_SESSION['started']??0)>43200)){$_SESSION=[];session_regenerate_id(true);}
if(isset($_SESSION['user']))$_SESSION['seen']=time();
function e($v){return htmlspecialchars((string)$v,ENT_QUOTES|ENT_SUBSTITUTE,'UTF-8');}
function money($v){return moneyCents((int)round((float)$v*100));}
function moneyCents(int $c):string{$a=abs($c);return ($c<0?'-':'').'R$ '.number_format(intdiv($a,100),0,',','.').','.str_pad((string)($a%100),2,'0',STR_PAD_LEFT);}
function storedLeadCents($v):int{if(is_string($v)){$n=parseCents($v);if($n!==null)return $n;}if((is_int($v)||is_float($v))&&is_finite((float)$v)&&$v>=0&&$v<=100000000)return (int)round($v*100);failStorage();}
function centsText(int $c):string{return intdiv($c,100).'.'.str_pad((string)($c%100),2,'0',STR_PAD_LEFT);}
function parseCents(string $s):?int{if(!preg_match('/^(\d{1,9})(?:[.,](\d{1,2}))?$/D',$s,$m))return null;$v=(int)$m[1]*100+(int)str_pad($m[2]??'',2,'0');return $v<=10000000000?$v:null;}
function post($k){return is_string($_POST[$k]??null)?trim($_POST[$k]):'';}
function query($k){return is_string($_GET[$k]??null)?trim($_GET[$k]):'';}
function validDate($s){if(!preg_match('/^(?:19\d\d|20\d\d|2100)-\d\d-\d\d$/D',$s))return false;$d=DateTime::createFromFormat('!Y-m-d',$s);return $d&&$d->format('Y-m-d')===$s;}
function validText(string $s,int $max,bool $required=true):bool{return (!$required||$s!=='')&&strlen($s)<=$max*4&&preg_match('//u',$s)===1&&preg_match_all('/./us',$s)<=$max&&!preg_match('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/',$s);}
function token(){return $_SESSION['csrf']??=bin2hex(random_bytes(32));}
function check(){if(!hash_equals(token(),post('csrf'))){http_response_code(403);exit('Solicitação inválida ou sessão expirada. Reabra a página.');}}
function csrf(){echo '<input type="hidden" name="csrf" value="'.e(token()).'">';}
function failStorage():never{http_response_code(503);exit('Não foi possível confirmar a gravação. Nenhuma alteração deve ser considerada salva. Tente novamente.');}
function atomicWrite(string $path,array $data):bool{
    try{$payload=json_encode($data,JSON_UNESCAPED_UNICODE|JSON_THROW_ON_ERROR);}catch(Throwable $e){error_log('ASSX: JSON inválido');return false;}
    $tmp=tempnam(dirname($path),'tmp-');if(!$tmp)return false;
    $ok=false;$f=@fopen($tmp,'wb');if($f){$ok=fwrite($f,$payload)===strlen($payload)&&fflush($f);if($ok&&function_exists('fsync'))$ok=fsync($f);fclose($f);}
    if($ok){$ok=chmod($tmp,0600)&&rename($tmp,$path);}if(!$ok){@unlink($tmp);error_log('ASSX: falha na gravação atômica');}return $ok;
}
function readAccount($path){if(!is_file($path))return null;$raw=@file_get_contents($path);if($raw===false)failStorage();try{$a=json_decode($raw,true,512,JSON_THROW_ON_ERROR);}catch(Throwable $e){failStorage();}if(!is_array($a)||!is_string($a['hash']??null)||!is_array($a['data']??null))failStorage();return $a;}
function validateStoredData(array $a,string $project):void {
    $d=$a['data'];$key=$project==='02-prospectflow'?'leads':'transactions';$rows=$d[$key]??[];
    if(!is_array($rows)||!array_is_list($rows)||count($rows)>1000)failStorage();$ids=[];
    foreach($rows as $r){if(!is_array($r)||!is_string($r['id']??null)||!preg_match('/^[a-zA-Z0-9_-]{1,80}$/D',$r['id'])||isset($ids[$r['id']])||!is_string($r['date']??null)||!validDate($r['date']))failStorage();$ids[$r['id']]=true;
        if($project==='02-prospectflow'){foreach(['empresa','contato','canal','stage','notes'] as $k)if(!is_string($r[$k]??null))failStorage();if(!in_array($r['stage'],['Novo','Em contato','Qualificado','Agendado','Ganho','Perdido'],true)||!in_array($r['canal'],['WhatsApp','Telefone','E-mail','LinkedIn'],true))failStorage();storedLeadCents($r['value']??null);foreach(['fit'=>40,'urgency'=>35,'access'=>25,'score'=>100] as $k=>$max)if(isset($r[$k])&&(!is_int($r[$k])||$r[$k]<0||$r[$k]>$max))failStorage();}
        else{foreach(['name','type','cat'] as $k)if(!is_string($r[$k]??null))failStorage();if(!in_array($r['type'],['Receita','Despesa'],true)||!is_int($r['cents']??null)||$r['cents']<=0||$r['cents']>10000000000)failStorage();}
    }
    if($project==='03-fincontrol'){if(isset($d['budget'])&&(!is_int($d['budget'])||$d['budget']<0||$d['budget']>10000000000))failStorage();$budgets=$d['budgets']??[];if(!is_array($budgets))failStorage();foreach($budgets as $m=>$v)if(!is_string($m)||!preg_match('/^(?:19\d\d|20\d\d|2100)-(0[1-9]|1[0-2])$/D',$m)||!is_int($v)||$v<=0||$v>10000000000)failStorage();}
}
function locked($path){$f=@fopen($path,'c');if(!$f||!flock($f,LOCK_EX))failStorage();return $f;}
function unlock($f){flock($f,LOCK_UN);fclose($f);}
function persist():void{global $account,$path,$keys;if(!empty($_SESSION['demo'])||!isset($account))return;foreach($keys as $k)if(array_key_exists($k,$_SESSION))$account['data'][$k]=$_SESSION[$k];if(!atomicWrite($path,$account))failStorage();}
function redirect($url='index.php',$save=false){if($save)persist();header('Location: '.$url,true,303);exit;}
function csvOut($filename,$header,$rows){header('Content-Type: text/csv; charset=UTF-8');header('Content-Disposition: attachment; filename="'.$filename.'"');$f=fopen('php://output','w');fwrite($f,"\xEF\xBB\xBF");fputcsv($f,$header,';','"','');foreach($rows as $row){$row=array_map(fn($v)=>preg_match('/^(?:[\x00-\x20\x7F\p{Z}]*[=+@\-]|[\t\r\n])/u',(string)$v)?"'".$v:$v,$row);fputcsv($f,$row,';','"','');}fclose($f);exit;}
$storage=getenv('ASSX_DATA_DIR')?:dirname(rtrim($_SERVER['DOCUMENT_ROOT'],'/')).'/assx-private-data';
if(!is_dir($storage)&&!@mkdir($storage,0700,true)&&!is_dir($storage))failStorage();
$storage=realpath($storage);$docroot=realpath($_SERVER['DOCUMENT_ROOT']);if(!$storage||!$docroot||$storage===$docroot||str_starts_with($storage,$docroot.DIRECTORY_SEPARATOR))failStorage();
$dir=$storage.'/'.$project;if(!is_dir($dir)&&!@mkdir($dir,0700,true)&&!is_dir($dir))failStorage();
function accountPath($dir,$u){return $dir.'/'.hash('sha256',$u).'.json';}
// Bounded shared limiter: no unbounded files for attacker-chosen usernames. Fail closed on disk errors.
function allowAuth($dir,$action,$u):bool{
    $f=locked($dir.'/.rate.lock');try{$p=$dir.'/.rate.json';$raw=is_file($p)?file_get_contents($p):'{}';if($raw===false)failStorage();$all=json_decode($raw,true);if(!is_array($all))failStorage();$now=time();$all=array_filter($all,fn($r)=>is_array($r)&&($r['until']??0)>$now);$ip=$_SERVER['REMOTE_ADDR']??'unknown';$limits=$action==='register'?[["reg-global",60,86400],["reg:$ip",8,3600]]:[["login-global",240,900],["login:$ip",50,900],["user:$u",10,900]];foreach($limits as [$k,$max,$ttl]){if(($all[$k]['n']??0)>=$max)return false;}if(count($all)>3000)return false;foreach($limits as [$k,$max,$ttl]){$all[$k]??=['n'=>0,'until'=>$now+$ttl];$all[$k]['n']++;}if(!atomicWrite($p,$all))failStorage();return true;}finally{unlock($f);}
}
function signedIn($u,$demo=false){session_regenerate_id(true);$_SESSION=['user'=>$u,'demo'=>$demo,'started'=>time(),'seen'=>time()];redirect();}
$errorAuth='';
if($_SERVER['REQUEST_METHOD']==='POST'&&in_array(post('action'),['login','register','demo','logout'],true)){
    check();$a=post('action');
    if($a==='logout'){$_SESSION=[];session_regenerate_id(true);redirect();}
    if($a==='demo')signedIn('demo:'.bin2hex(random_bytes(16)),true);
    $u=strtolower(post('username'));$pw=is_string($_POST['password']??null)?$_POST['password']:'';
    if(!preg_match('/^[a-z0-9_.-]{3,40}$/D',$u)||strlen($pw)<8||strlen($pw)>128||str_contains($pw,"\0")){$errorAuth='Confira usuário e senha. Use 3–40 caracteres no usuário e 8–128 bytes na senha.';}
    elseif($a==='register'&&(getenv('ASSX_REGISTRATION')==='closed'||strlen($pw)<12||strlen($pw)>72)){$errorAuth='Cadastro indisponível ou senha inválida. Para novas contas, use 12–72 bytes.';}
    elseif(!allowAuth($dir,$a,$u)){http_response_code(429);$errorAuth='Limite de tentativas atingido. Tente mais tarde.';}
    else{$p=accountPath($dir,$u);$f=($a==='register'||is_file($p))?locked($p.'.lock'):null;try{$acc=readAccount($p);
        if($a==='register'){
            if($acc){$errorAuth='Usuário indisponível.';}else{if(!atomicWrite($p,['hash'=>password_hash($pw,PASSWORD_DEFAULT),'data'=>[]]))failStorage();signedIn($u);}
        }else{if(password_verify($pw,$acc['hash']??'$2y$10$7qJOaV0Dz7Hq5j7D.AJs3uB/lc2.zKUGDDCkdiWBEyAxMVxGpvP0G')&&$acc)signedIn($u);$errorAuth='Usuário ou senha inválidos.';}
    }finally{if($f)unlock($f);}}
}
if(!isset($_SESSION['user'])){?><!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title><?=e($projectName)?> · Acesso</title><script src="/assets/theme.js"></script><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="/assets/premium.css"></head><body data-product="<?=$project==='02-prospectflow'?'crm':'fin'?>"><main class="shell auth"><a class="backlink" href="/">← Portfólio</a><section class="panel"><p class="eyebrow">WORKSPACE · DEMONSTRAÇÃO</p><h1><?=e($projectName)?><span class="dot">.</span></h1><p class="muted">Explore o painel sem cadastro ou crie uma conta isolada para guardar dados fictícios.</p><?php if($errorAuth):?><div class="notice error" role="alert"><?=e($errorAuth)?></div><?php endif;?><form method="post"><?php csrf();?><label for="username">Usuário</label><input id="username" name="username" required minlength="3" maxlength="40" autocomplete="username"><label for="password">Senha</label><input id="password" name="password" type="password" required minlength="8" maxlength="128" autocomplete="current-password"><div class="formactions"><button name="action" value="login">Entrar</button><?php if(getenv('ASSX_REGISTRATION')!=='closed'):?><button class="secondary" name="action" value="register">Criar conta</button><?php endif;?></div><small class="muted">Novas contas: mínimo de 12 bytes, máximo de 72. Não reutilize senhas reais.</small></form><hr><form method="post"><?php csrf();?><button class="secondary wide" name="action" value="demo">Explorar demonstração →</button></form><p class="muted">Somente dados fictícios. O modo demo é temporário; contas criadas persistem no servidor. Sessões expiram por inatividade.</p></section></main><script src="/assets/ui.js" defer></script></body></html><?php exit;}
if(empty($_SESSION['demo'])){$path=accountPath($dir,$_SESSION['user']);$lock=locked($path.'.lock');$account=readAccount($path);if(!$account){$_SESSION=[];redirect();}validateStoredData($account,$project);$keys=$project==='02-prospectflow'?['leads']:['transactions','budget','goal','budgets'];foreach($keys as $k){unset($_SESSION[$k]);if(array_key_exists($k,$account['data']))$_SESSION[$k]=$account['data'][$k];}register_shutdown_function(fn()=>unlock($lock));}
function rowIndex($rows,$id){foreach($rows as $i=>$r)if($r['id']===$id)return $i;return null;}
function createNonce(){return bin2hex(random_bytes(16));}
function createId():?string{$n=post('new_id');$sig=post('new_sig');if(!preg_match('/^[a-f0-9]{32}$/D',$n)||!hash_equals(hash_hmac('sha256',$n,token()),$sig))return null;return $n;}
function createFields(){ $n=createNonce();echo '<input type="hidden" name="new_id" value="'.e($n).'"><input type="hidden" name="new_sig" value="'.e(hash_hmac('sha256',$n,token())).'">';}
function revision($r){return hash('sha256',json_encode($r,JSON_UNESCAPED_UNICODE|JSON_INVALID_UTF8_SUBSTITUTE));}
function versionOK($r){return hash_equals(revision($r),post('rev'));}
function headPage($name,$sub){?><!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><title><?=e($name)?> · Workspace</title><script src="/assets/theme.js"></script><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="/assets/premium.css"><script src="/assets/ui.js" defer></script></head><body data-product="<?=$name==='ProspectFlow'?'crm':'fin'?>"><a class="skip" href="#main">Ir ao conteúdo</a><header><div class="shell nav"><a class="brand" href="index.php"><?=e($name)?><span class="dot">.</span></a><div class="actions"><a class="backlink" href="/">Portfólio</a><span class="tag"><?=empty($_SESSION['demo'])?'CONTA · '.e($_SESSION['user']):'DEMONSTRAÇÃO'?></span><form method="post"><?php csrf();?><button class="secondary tiny" name="action" value="logout">Sair</button></form></div></div></header><main id="main" class="shell"><section class="hero"><div><p class="eyebrow">WORKSPACE / VISÃO GERAL</p><h1><?=e($name)?></h1><p><?=e($sub)?></p></div><span class="pill"><?=empty($_SESSION['demo'])?'Conta persistente':'Ambiente de teste'?></span></section><?php }
function footPage(){?><footer>ASSX · Portfólio demonstrativo · <?=empty($_SESSION['demo'])?'Dados persistentes por conta.':'Dados temporários por sessão.'?> Utilize dados fictícios.</footer></main></body></html><?php }
