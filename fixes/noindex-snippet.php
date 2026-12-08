<?php
/**
 * SEO: noindex + виключення з карти сайту Yoast для тонких дублікатів гібридів
 * і службових сторінок WooCommerce. Сторінки лишаються доступними (реклама, QR-коди).
 */
function mais_seo_noindex_ids() {
	return array(
		// Дублікати гібридів, для яких є повна сторінка /product/
		12351, 12394, 12699, 12511, 12046, 12865, 10338, 10635, 10653, 10667, 10680, 11473, 10620, 11513,
		// Гібриди, яких немає в актуальному прайсі
		8606, 8610, 10713, 11466, 8632, 8561, 10703, 10297,
		// HTML-мапа сайту
		4191,
	);
}

function mais_is_system_page( $post ) {
	$slug = urldecode( $post->post_name );
	return (bool) preg_match( '/^(cart|checkout|my-account|shop)(-\d+)?$/', $slug )
		|| in_array( $slug, array( 'мій-кошик', 'моє-оформлення' ), true );
}

function mais_should_noindex( $post_id ) {
	$post = get_post( $post_id );
	if ( ! $post || 'page' !== $post->post_type ) {
		return false;
	}
	return in_array( (int) $post_id, mais_seo_noindex_ids(), true ) || mais_is_system_page( $post );
}

add_filter( 'wpseo_robots', function ( $robots ) {
	if ( is_page() && mais_should_noindex( get_queried_object_id() ) ) {
		return 'noindex, follow';
	}
	return $robots;
} );

add_filter( 'wpseo_exclude_from_sitemap_by_post_ids', function ( $ids ) {
	$pages = get_posts( array(
		'post_type'   => 'page',
		'post_status' => 'publish',
		'numberposts' => -1,
		'fields'      => 'ids',
		'lang'        => '',
	) );
	foreach ( $pages as $id ) {
		if ( mais_should_noindex( $id ) ) {
			$ids[] = $id;
		}
	}
	return array_values( array_unique( array_merge( (array) $ids, mais_seo_noindex_ids() ) ) );
} );
