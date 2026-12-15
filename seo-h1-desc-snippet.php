<?php
/* ==========================================================================
 * MAIS — один H1 на сторінці + опис (meta description) там, де його немає
 *  1) Тема виводить свій H1 у шапці (#pageheader), а сторінка має власний H1 у тексті.
 *     Якщо H1 більше одного: прихований H1 шапки → <div> (вигляд не змінюється),
 *     а решта зайвих H1 → <h2> (атрибути й інлайн-стилі зберігаються).
 *  2) Порожній опис Yoast заповнюється: гібриди — з hybrids/schema-hybrids.json,
 *     окремі сторінки — текстом нижче, решта — з перших речень тексту сторінки.
 *     Описи, заповнені в Yoast вручну, не змінюються.
 * Вставити в кінець functions.php (після блоку schema — потрібна mais_schema_data()).
 * ========================================================================== */

function mais_one_h1( $html ) {
	if ( substr_count( $html, '<h1' ) < 2 ) {
		return $html;
	}
	// 1. заголовок шапки теми прихований на сторінках з власним героєм (H1 зі шрифтом Mais Montserrat) → <div>
	if ( strpos( $html, "<h1 style=\"font-family:'Mais Montserrat'" ) !== false ) {
		$html = preg_replace( '~<h1 class="entry-title" itemprop="name">(.*?)</h1>~su', '<div class="entry-title" itemprop="name">$1</div>', $html, 1 );
	}
	// 2. усі H1 після першого → H2
	$n = 0;
	return preg_replace_callback(
		'~<h1(\s[^>]*)?>(.*?)</h1>~su',
		function ( $m ) use ( &$n ) {
			return ++$n === 1 ? $m[0] : '<h2' . ( isset( $m[1] ) ? $m[1] : '' ) . '>' . $m[2] . '</h2>';
		},
		$html
	);
}
add_action( 'template_redirect', function () {
	if ( is_admin() || wp_doing_ajax() || is_feed() || ( defined( 'REST_REQUEST' ) && REST_REQUEST ) ) {
		return;
	}
	ob_start( 'mais_one_h1' );
}, 2 );

/* Описи для окремих сторінок (ключ — slug) */
function mais_manual_descriptions() {
	return array(
		'vyroshchuvannia-kukurudzy-pytannia' => 'Вирощування кукурудзи: 250+ відповідей агрономів Маїс — сівозміна, обробіток ґрунту, удобрення, гібриди, сівба й густота, бур\'яни, шкідники, хвороби, збирання.',
		'kalkuliator-zhyvlennia-kukurudzy'   => 'Калькулятор живлення кукурудзи: скільки азоту, фосфору, калію та води потрібно на запланований урожай. Безкоштовний розрахунок від агрономів Маїс.',
	);
}

function mais_fill_description( $desc ) {
	if ( trim( (string) $desc ) !== '' || ! is_singular() && ! is_tax() ) {
		return $desc;
	}
	$id = get_queried_object_id();
	// гібриди
	if ( function_exists( 'mais_schema_data' ) ) {
		$d = mais_schema_data();
		if ( ! empty( $d[ (string) $id ]['product']['description'] ) ) {
			return $d[ (string) $id ]['product']['description'];
		}
	}
	// вручну
	$obj  = get_queried_object();
	$slug = isset( $obj->post_name ) ? urldecode( $obj->post_name ) : ( isset( $obj->slug ) ? urldecode( $obj->slug ) : '' );
	$man  = mais_manual_descriptions();
	if ( isset( $man[ $slug ] ) ) {
		return $man[ $slug ];
	}
	// з тексту
	if ( is_tax() ) {
		$raw = term_description( $id );
	} else {
		$raw = has_excerpt( $id ) ? get_the_excerpt( $id ) : get_post_field( 'post_content', $id );
	}
	$txt = trim( preg_replace( '~\s+~u', ' ', html_entity_decode( wp_strip_all_tags( strip_shortcodes( (string) $raw ) ), ENT_QUOTES, 'UTF-8' ) ) );
	if ( mb_strlen( $txt ) < 50 ) {
		return $desc;
	}
	if ( mb_strlen( $txt ) > 155 ) {
		$txt = rtrim( mb_substr( $txt, 0, mb_strrpos( mb_substr( $txt, 0, 155 ), ' ' ) ), ' ,;:–-' ) . '…';
	}
	return $txt;
}
add_filter( 'wpseo_metadesc', 'mais_fill_description', 20 );
add_filter( 'wpseo_opengraph_desc', 'mais_fill_description', 20 );
