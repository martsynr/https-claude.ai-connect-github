<?php
// Exit if accessed directly
if ( !defined( 'ABSPATH' ) ) exit;

// BEGIN ENQUEUE PARENT ACTION
// AUTO GENERATED - Do not modify or remove comment markers above or below:

if ( !function_exists( 'chld_thm_cfg_locale_css' ) ):
    function chld_thm_cfg_locale_css( $uri ){
        if ( empty( $uri ) && is_rtl() && file_exists( get_template_directory() . '/rtl.css' ) )
            $uri = get_template_directory_uri() . '/rtl.css';
        return $uri;
    }
endif;
add_filter( 'locale_stylesheet_uri', 'chld_thm_cfg_locale_css' );

// END ENQUEUE PARENT ACTION



//-----------------------

/*
 * Add widgets
 */
register_sidebar( array(
        'name' => __( 'Phones Top' ),
        'id' => 'top-area',
        'description' => __( 'All phones' ),
        'before_widget' => '',
        'after_widget' => '',
        'before_title' => '<h3>',
        'after_title' => '</h3>',
) );
register_sidebar( array(
        'name' => __( 'CallBack Form' ),
        'id' => 'callback-form',
        'description' => __( 'Data' ),
        'before_widget' => '',
        'after_widget' => '',
        'before_title' => '<h3>',
        'after_title' => '</h3>',
) );

/*
 * Themes .css
 */
function new_style_load() {
	$theme_uri = get_template_directory_uri();
	wp_register_style('new_style', $theme_uri.'/style.css');
	wp_enqueue_style('new_style');
}
add_action('wp_enqueue_scripts', 'new_style_load');


/*
 * We display the child pages on the parent page
 * shortcode: [devise_childpages]
 * php-code in the templates: <?php devise_list_child_pages(); ?>
 */
function devise_list_child_pages() {
	global $post;
	$string = ''; // PHP 8: змінна має бути визначена, навіть якщо дочірніх сторінок немає

	//if ( is_page() && $post->post_parent )
	//	$childpages = wp_list_pages( 'sort_column=menu_order&title_li=&child_of=' . $post->post_parent . '&echo=0' );
	//else
		$childpages = wp_list_pages( 'sort_column=menu_order&title_li=&child_of=' . $post->ID . '&echo=0' );

	if ( $childpages ) {
		$string = '<ul>' . $childpages . '</ul>';
	}
	return $string;
}
add_shortcode('devise_childpages', 'devise_list_child_pages');



// колонка "ID" в админке http://dimox.name/adding-id-column-to-wordpress-admin-area/
add_action('admin_init', 'admin_area_ID');
function admin_area_ID() {
  // для таксономий (рубрик, меток и т.д.)
  foreach (get_taxonomies() as $taxonomy) {
    add_action("manage_edit-{$taxonomy}_columns", 'tax_add_col');
    add_filter("manage_edit-{$taxonomy}_sortable_columns", 'tax_add_col');
    add_filter("manage_{$taxonomy}_custom_column", 'tax_show_id', 10, 3);
  }
  add_action('admin_print_styles-edit-tags.php', 'tax_id_style');
  function tax_add_col($columns) {return $columns + array ('tax_id' => 'ID');}
  function tax_show_id($v, $name, $id) {return 'tax_id' === $name ? $id : $v;}
  function tax_id_style() {print '<style>#tax_id{width:4em}</style>';}
  // для постов и страниц
  add_filter('manage_posts_columns', 'posts_add_col', 5);
  add_action('manage_posts_custom_column', 'posts_show_id', 5, 2);
  add_filter('manage_pages_columns', 'posts_add_col', 5);
  add_action('manage_pages_custom_column', 'posts_show_id', 5, 2);
  add_action('admin_print_styles-edit.php', 'posts_id_style');
  function posts_add_col($defaults) {$defaults['wps_post_id'] = __('ID'); return $defaults;}
  function posts_show_id($column_name, $id) {if ($column_name === 'wps_post_id') echo $id;}
  function posts_id_style() {print '<style>#wps_post_id{width:4em}</style>';}
}



// Delete <link rel="la-bu-da"...
remove_action ( 'wp_head', 'wp_shortlink_wp_head', 10,0 );
remove_action('wp_head','adjacent_posts_rel_link_wp_head');
remove_action('wp_head','feed_links_extra', 3);

// отключает иконки emoji
remove_action( 'wp_head', 'print_emoji_detection_script', 7 );
remove_action( 'admin_print_scripts', 'print_emoji_detection_script' );
remove_action( 'wp_print_styles', 'print_emoji_styles' );
remove_action( 'admin_print_styles', 'print_emoji_styles' );
remove_filter( 'the_content_feed', 'wp_staticize_emoji' );
remove_filter( 'comment_text_rss', 'wp_staticize_emoji' );
remove_filter( 'wp_mail', 'wp_staticize_emoji_for_email' );
//----- end --



// Отключение rss ленты
function fb_disable_feed() {
    wp_redirect(get_option('siteurl'));
}

add_action('do_feed', 'fb_disable_feed', 1);
add_action('do_feed_rdf', 'fb_disable_feed', 1);
add_action('do_feed_rss', 'fb_disable_feed', 1);
add_action('do_feed_rss2', 'fb_disable_feed', 1);
add_action('do_feed_atom', 'fb_disable_feed', 1);

remove_action( 'wp_head', 'feed_links_extra', 3 );
remove_action( 'wp_head', 'feed_links', 2 );
remove_action( 'wp_head', 'rsd_link' );
remove_action( 'wp_head', 'wlwmanifest_link' );
//----- end --



// --- Произвольные поля: Цена
function get_my_custom_field_price() {
    global $post;
	$price = get_post_meta($post->ID, "price_product", true);
    return ( empty($price) ? '' : '<div class="block_btn price_product">Цена: <span>'.$price.' грн.</span><div class="piece_product">1 мешок (80 000 семян)</div></div>' );
}
add_shortcode('price_product', 'get_my_custom_field_price');

// --- Шорткод кнопки "Купить в 1 клик"
function true_btn_pay( $atts, $shortcode_content = null ) {
	$params = shortcode_atts( array(
		'title' => 'Вы можете купить семена гибрида сделав быстрый заказ:'
	), $atts );

	return "<div class=\"in_this\">
		{$params['title']}" . do_shortcode($shortcode_content) . "
		" . do_shortcode('[price_product]') . "
		<div class=\"block_btn\">
			<a class=\"kad-btn btn-shortcode kad-btn-primary quickorder fancybox-inline\" href=\"#quickorder\">КУПИТЬ В 1 КЛИК<i class=\"icon-cart4\"></i></a>
		</div>
		<div class=\"row help\">
			<div class=\"separ\"></div>
			<div class=\"col-sm-3\">
				<img src=\"/wp-content/uploads/free-consult.png\" alt=\"Бесплатные консультации\" />
			</div>
			<div class=\"col-sm-9 text-left\">Нужна бесплатная консультация?<br />Звони:<ul><li><i class=\"icon-mobile\"></i> <a href=\"tel:0800302215\">0(800) 30-22-15</a> (все звонки на территории Украины бесплатны)</li><li><i class=\"icon-phone\"></i> <a href=\"tel:0566322215\">(05663) 2-22-15</a></li><li><i class=\"icon-clock\"></i> Пн&ndash;Пт: 8:00&ndash;17:00</li></ul></div>
		</div>
	</div>";
}
add_shortcode( 'btn_pay', 'true_btn_pay' );


// --- CF7: закрыть всплывающее окно после отправки формы 4075
// (старые вызовы ga() и Яндекс.Метрики убраны: этих счётчиков на сайте нет, вызов ломал скрипт)
add_action( 'wp_footer', 'mycustom_wp_footer' );
function mycustom_wp_footer() {
?>
<script type="text/javascript">
document.addEventListener( 'wpcf7mailsent', function( event ) {
    if ( '4075' == event.detail.contactFormId ) {
        setTimeout(function(){ if (window.jQuery && jQuery.fancybox) { jQuery.fancybox.close(); } }, 1500);
    }
}, false );
</script>
<?php
}



/*
 * noindex для служебных параметров
 */
function wph_noindex_follow() {
    if(isset($_GET['gibrid']) || isset($_GET['from'])) {
        echo '<meta name="robots" content="noindex, follow" />'.PHP_EOL;
    }
}
add_action('wp_head', 'wph_noindex_follow');



/*
 * Гео-редирект для Польши + редирект ?gibrid
 */
function true_301_redirect() {
	require_once get_stylesheet_directory() . '/sxgeo/SxGeo.php'; // Используем get_stylesheet_directory() для правильного пути в дочерней теме
    $SxGeo = new SxGeo( get_stylesheet_directory() . '/sxgeo/SxGeo.dat' );
    // Определяем IP пользователя
    if (isset($_SERVER["HTTP_CF_CONNECTING_IP"])) {
        //HTTP_CF_CONNECTING_IP нужен в том случае, если ваш сайт работает через Cloudflare
		$user_ip = $_SERVER["HTTP_CF_CONNECTING_IP"];
    } else {
        $user_ip = $_SERVER['REMOTE_ADDR'];
    }
    // Получаем код страны
    $country = $SxGeo->getCountry($user_ip); // Возвращает двухзначный ISO-код страны (например, UA)
    // Выполняем перенаправление, если пользователь из Польши
    if ($country === 'PL') {
        wp_redirect("https://www.kozackakukurydza.pl/", 302);
        exit;
    }
    // Очищаем объект SxGeo
    unset($SxGeo);

	/* https://misha.blog/wordpress/kak-izmenit-url-functions-php.html */
	if( isset($_GET['gibrid']) ) :
			wp_redirect( site_url( '/katalog-gibridov-kukuruzy/' ), 301 );
			exit();
	endif;
}
add_action('template_redirect', 'true_301_redirect');



/*
 * "Хлебные крошки" для WordPress
 * автор: Dimox http://dimox.name/wordpress-breadcrumbs-without-a-plugin/
 * версия: 2019.03.03
 * лицензия: MIT
*/
function dimox_breadcrumbs() {

  /* === ОПЦИИ (тексты на языке текущей страницы Polylang) === */
  $lang = function_exists( 'pll_current_language' ) ? pll_current_language() : 'uk';
  $i18n = array(
    'uk' => array( 'Головна', 'Результати пошуку за запитом "%s"', 'Записи з тегом "%s"', 'Статті автора %s', 'Помилка 404', 'Сторінка %s', 'Сторінка коментарів %s' ),
    'ru' => array( 'Главная', 'Результаты поиска по запросу "%s"', 'Записи с тегом "%s"', 'Статьи автора %s', 'Ошибка 404', 'Страница %s', 'Страница комментариев %s' ),
    'en' => array( 'Home', 'Search results for "%s"', 'Posts tagged "%s"', 'Articles by %s', 'Error 404', 'Page %s', 'Comments page %s' ),
    'cs' => array( 'Domů', 'Výsledky hledání pro "%s"', 'Příspěvky se štítkem "%s"', 'Články autora %s', 'Chyba 404', 'Stránka %s', 'Stránka komentářů %s' ),
  );
  $tr = isset( $i18n[ $lang ] ) ? $i18n[ $lang ] : $i18n['uk'];
  $text['home']     = $tr[0]; // текст ссылки "Главная"
  $text['category'] = '%s'; // текст для страницы рубрики
  $text['search']   = $tr[1]; // текст для страницы с результатами поиска
  $text['tag']      = $tr[2]; // текст для страницы тега
  $text['author']   = $tr[3]; // текст для страницы автора
  $text['404']      = $tr[4]; // текст для страницы 404
  $text['page']     = $tr[5]; // текст 'Страница N'
  $text['cpage']    = $tr[6]; // текст 'Страница комментариев N'

  $wrap_before    = '<div class="breadcrumbs" itemscope itemtype="https://schema.org/BreadcrumbList">'; // открывающий тег обертки
  $wrap_after     = '</div><!-- .breadcrumbs -->'; // закрывающий тег обертки
  $sep            = '<span class="breadcrumbs__separator"> › </span>'; // разделитель между "крошками"
  $before         = '<span class="breadcrumbs__current">'; // тег перед текущей "крошкой"
  $after          = '</span>'; // тег после текущей "крошки"

  $show_on_home   = 0; // 1 - показывать "хлебные крошки" на главной странице, 0 - не показывать
  $show_home_link = 1; // 1 - показывать ссылку "Главная", 0 - не показывать
  $show_current   = 1; // 1 - показывать название текущей страницы, 0 - не показывать
  $show_last_sep  = 1; // 1 - показывать последний разделитель, когда название текущей страницы не отображается, 0 - не показывать
  /* === КОНЕЦ ОПЦИЙ === */

  global $post;
  $home_url       = function_exists( 'pll_home_url' ) ? pll_home_url() : home_url('/');
  $link           = '<span itemprop="itemListElement" itemscope itemtype="https://schema.org/ListItem">';
  $link          .= '<a class="breadcrumbs__link" href="%1$s" itemprop="item"><span itemprop="name">%2$s</span></a>';
  $link          .= '<meta itemprop="position" content="%3$s" />';
  $link          .= '</span>';
  $parent_id      = ( $post ) ? $post->post_parent : '';
  $home_link      = sprintf( $link, $home_url, $text['home'], 1 );

  if ( is_home() || is_front_page() ) {

    if ( $show_on_home ) echo $wrap_before . $home_link . $wrap_after;

  } else {

    $position = 0;

    echo $wrap_before;

    if ( $show_home_link ) {
      $position += 1;
      echo $home_link;
    }

    if ( is_category() ) {
      $parents = get_ancestors( get_query_var('cat'), 'category' );
      foreach ( array_reverse( $parents ) as $cat ) {
        $position += 1;
        if ( $position > 1 ) echo $sep;
        echo sprintf( $link, get_category_link( $cat ), get_cat_name( $cat ), $position );
      }
      if ( get_query_var( 'paged' ) ) {
        $position += 1;
        $cat = get_query_var('cat');
        echo $sep . sprintf( $link, get_category_link( $cat ), get_cat_name( $cat ), $position );
        echo $sep . $before . sprintf( $text['page'], get_query_var( 'paged' ) ) . $after;
      } else {
        if ( $show_current ) {
          if ( $position >= 1 ) echo $sep;
          echo $before . sprintf( $text['category'], single_cat_title( '', false ) ) . $after;
        } elseif ( $show_last_sep ) echo $sep;
      }

    } elseif ( is_search() ) {
      if ( get_query_var( 'paged' ) ) {
        $position += 1;
        if ( $show_home_link ) echo $sep;
        echo sprintf( $link, $home_url . '?s=' . get_search_query(), sprintf( $text['search'], get_search_query() ), $position );
        echo $sep . $before . sprintf( $text['page'], get_query_var( 'paged' ) ) . $after;
      } else {
        if ( $show_current ) {
          if ( $position >= 1 ) echo $sep;
          echo $before . sprintf( $text['search'], get_search_query() ) . $after;
        } elseif ( $show_last_sep ) echo $sep;
      }

    } elseif ( is_year() ) {
      if ( $show_home_link && $show_current ) echo $sep;
      if ( $show_current ) echo $before . get_the_time('Y') . $after;
      elseif ( $show_home_link && $show_last_sep ) echo $sep;

    } elseif ( is_month() ) {
      if ( $show_home_link ) echo $sep;
      $position += 1;
      echo sprintf( $link, get_year_link( get_the_time('Y') ), get_the_time('Y'), $position );
      if ( $show_current ) echo $sep . $before . get_the_time('F') . $after;
      elseif ( $show_last_sep ) echo $sep;

    } elseif ( is_day() ) {
      if ( $show_home_link ) echo $sep;
      $position += 1;
      echo sprintf( $link, get_year_link( get_the_time('Y') ), get_the_time('Y'), $position ) . $sep;
      $position += 1;
      echo sprintf( $link, get_month_link( get_the_time('Y'), get_the_time('m') ), get_the_time('F'), $position );
      if ( $show_current ) echo $sep . $before . get_the_time('d') . $after;
      elseif ( $show_last_sep ) echo $sep;

    } elseif ( is_single() && ! is_attachment() ) {
      if ( get_post_type() != 'post' ) {
        $position += 1;
        $post_type = get_post_type_object( get_post_type() );
        if ( $position > 1 ) echo $sep;
        echo sprintf( $link, get_post_type_archive_link( $post_type->name ), $post_type->labels->name, $position );
        if ( $show_current ) echo $sep . $before . get_the_title() . $after;
        elseif ( $show_last_sep ) echo $sep;
      } else {
        $cat = get_the_category(); $catID = $cat[0]->cat_ID;
        $parents = get_ancestors( $catID, 'category' );
        $parents = array_reverse( $parents );
        $parents[] = $catID;
        foreach ( $parents as $cat ) {
          $position += 1;
          if ( $position > 1 ) echo $sep;
          echo sprintf( $link, get_category_link( $cat ), get_cat_name( $cat ), $position );
        }
        if ( get_query_var( 'cpage' ) ) {
          $position += 1;
          echo $sep . sprintf( $link, get_permalink(), get_the_title(), $position );
          echo $sep . $before . sprintf( $text['cpage'], get_query_var( 'cpage' ) ) . $after;
        } else {
          if ( $show_current ) echo $sep . $before . get_the_title() . $after;
          elseif ( $show_last_sep ) echo $sep;
        }
      }

    } elseif ( is_post_type_archive() ) {
      $post_type = get_post_type_object( get_post_type() );
      if ( get_query_var( 'paged' ) ) {
        $position += 1;
        if ( $position > 1 ) echo $sep;
        echo sprintf( $link, get_post_type_archive_link( $post_type->name ), $post_type->label, $position );
        echo $sep . $before . sprintf( $text['page'], get_query_var( 'paged' ) ) . $after;
      } else {
        if ( $show_home_link && $show_current ) echo $sep;
        if ( $show_current ) echo $before . $post_type->label . $after;
        elseif ( $show_home_link && $show_last_sep ) echo $sep;
      }

    } elseif ( is_attachment() ) {
      $parent = get_post( $parent_id );
      $cat = get_the_category( $parent->ID ); $catID = $cat[0]->cat_ID;
      $parents = get_ancestors( $catID, 'category' );
      $parents = array_reverse( $parents );
      $parents[] = $catID;
      foreach ( $parents as $cat ) {
        $position += 1;
        if ( $position > 1 ) echo $sep;
        echo sprintf( $link, get_category_link( $cat ), get_cat_name( $cat ), $position );
      }
      $position += 1;
      echo $sep . sprintf( $link, get_permalink( $parent ), $parent->post_title, $position );
      if ( $show_current ) echo $sep . $before . get_the_title() . $after;
      elseif ( $show_last_sep ) echo $sep;

    } elseif ( is_page() && ! $parent_id ) {
      if ( $show_home_link && $show_current ) echo $sep;
      if ( $show_current ) echo $before . get_the_title() . $after;
      elseif ( $show_home_link && $show_last_sep ) echo $sep;

    } elseif ( is_page() && $parent_id ) {
      $parents = get_post_ancestors( get_the_ID() );
      foreach ( array_reverse( $parents ) as $pageID ) {
        $position += 1;
        if ( $position > 1 ) echo $sep;
        echo sprintf( $link, get_page_link( $pageID ), get_the_title( $pageID ), $position );
      }
      if ( $show_current ) echo $sep . $before . get_the_title() . $after;
      elseif ( $show_last_sep ) echo $sep;

    } elseif ( is_tag() ) {
      if ( get_query_var( 'paged' ) ) {
        $position += 1;
        $tagID = get_query_var( 'tag_id' );
        echo $sep . sprintf( $link, get_tag_link( $tagID ), single_tag_title( '', false ), $position );
        echo $sep . $before . sprintf( $text['page'], get_query_var( 'paged' ) ) . $after;
      } else {
        if ( $show_home_link && $show_current ) echo $sep;
        if ( $show_current ) echo $before . sprintf( $text['tag'], single_tag_title( '', false ) ) . $after;
        elseif ( $show_home_link && $show_last_sep ) echo $sep;
      }

    } elseif ( is_author() ) {
      $author = get_userdata( get_query_var( 'author' ) );
      if ( get_query_var( 'paged' ) ) {
        $position += 1;
        echo $sep . sprintf( $link, get_author_posts_url( $author->ID ), sprintf( $text['author'], $author->display_name ), $position );
        echo $sep . $before . sprintf( $text['page'], get_query_var( 'paged' ) ) . $after;
      } else {
        if ( $show_home_link && $show_current ) echo $sep;
        if ( $show_current ) echo $before . sprintf( $text['author'], $author->display_name ) . $after;
        elseif ( $show_home_link && $show_last_sep ) echo $sep;
      }

    } elseif ( is_404() ) {
      if ( $show_home_link && $show_current ) echo $sep;
      if ( $show_current ) echo $before . $text['404'] . $after;
      elseif ( $show_last_sep ) echo $sep;

    } elseif ( has_post_format() && ! is_singular() ) {
      if ( $show_home_link && $show_current ) echo $sep;
      echo get_post_format_string( get_post_format() );
    }

    echo $wrap_after;

  }
} // end of dimox_breadcrumbs()



/*
 * Одиниці після ціни: "/1 мішок"
 * (раніше тут викликалась застаріла woocommerce_price(), результат якої все одно не використовувався)
 */
add_filter( 'woocommerce_get_price_html', 'wc_custom_price', 10, 2 );
function wc_custom_price( $price, $product ) {
  if ( function_exists( 'pll_current_language' ) && 'ru' === pll_current_language() )
    return $price . '/1 мешок';
  return $price . '/1 мішок';
}



//Как заменить символ гривны
add_filter( 'woocommerce_currencies', 'add_my_currency' );
function add_my_currency( $currencies ) {
     $currencies['UAH'] = __( 'Українська гривня', 'woocommerce' );
     return $currencies;
}
add_filter('woocommerce_currency_symbol', 'add_my_currency_symbol', 10, 2);
function add_my_currency_symbol( $currency_symbol, $currency ) {
     switch( $currency ) {
         case 'UAH': $currency_symbol = 'грн.'; break;
     }
     return $currency_symbol;
}




// Хлебные крошки в Woocommerce
function woocommerce_breadcrumb( $args = array() ) {
  $args = wp_parse_args( $args, apply_filters( 'woocommerce_breadcrumb_defaults', array(
    'delimiter'   => ' / ',
    'wrap_before' => '',
    'wrap_after'  => '',
    'before'      => '',
    'after'       => '',
    'home'        => _x( 'Home', 'breadcrumb', 'woocommerce' ),
  ) ) );

  $breadcrumbs = new WC_Breadcrumb();

  if ( ! empty( $args['home'] ) ) {
    $breadcrumbs->add_crumb( $args['home'], apply_filters( 'woocommerce_breadcrumb_home_url', home_url() ) );
  }

  $args['breadcrumb'] = $breadcrumbs->generate();

  /**
   * @hooked WC_Structured_Data::generate_breadcrumblist_data() - 10
   */
  do_action( 'woocommerce_breadcrumb', $breadcrumbs, $args );

  wc_get_template( 'global/breadcrumb.php', $args );
}



// добавим наш текст в тайтл только для товаров
add_filter('pre_get_document_title', 'change_the_product_title');
function change_the_product_title( $title = '' ) {
    if ( ! function_exists( 'is_product' ) || ! is_product() ) {
        return $title; // PHP 8: для остальных страниц возвращаем как было
    }
    $name = single_post_title( '', false );
    $my_lang = function_exists( 'pll_current_language' ) ? pll_current_language() : 'uk';
    if ( $my_lang == 'ru' )
      $title = 'Купить ' . $name . ' - семена кукурузы ураинского производителя МАИС Днепр';
    else
      $title = 'Купити ' . $name . ' - насіння кукурудзи від українського виробника МАИС Дніпро';
    return $title;
}



/* Мета-поля для категорий товаров */
// https://seo-mayak.com/sozdanie-bloga/plaginy-wordpress/title-description-keywords-i-h1-dlya-kategorij-tovarov-woocommerce.html
add_action("product_cat_edit_form_fields", 'mayak_meta_product_cat');
function mayak_meta_product_cat($term){
    ?>
        <tr class="form-field">
            <th scope="row" valign="top"><label>Заголовок (title)</label></th>
            <td>
                <input type="text" name="mayak[title]" value="<?php echo esc_attr( get_term_meta( $term->term_id, 'title', 1 ) ) ?>"><br />
                <p class="description">Не более 60 знаков, включая пробелы</p>
            </td>
        </tr>
        <tr class="form-field">
            <th scope="row" valign="top"><label>Краткое описание (description)</label></th>
            <td>
                <input type="text" name="mayak[description]" value="<?php echo esc_attr( get_term_meta( $term->term_id, 'description', 1 ) ) ?>"><br />
                <p class="description">Краткое описание (description)</p>
            </td>
        </tr>
        <tr class="form-field">
            <th scope="row" valign="top"><label>Заголовок h1</label></th>
            <td>
                <input type="text" name="mayak[h1]" value="<?php echo esc_attr( get_term_meta( $term->term_id, 'h1', 1 ) ) ?>"><br />
                <p class="description">Заголовок страницы</p>
            </td>
        </tr>
        <tr class="form-field">
            <th scope="row" valign="top"><label>Ключевые слова</label></th>
            <td>
                <input type="text" name="mayak[keywords]" value="<?php echo esc_attr( get_term_meta( $term->term_id, 'keywords', 1 ) ) ?>"><br />
                <p class="description">Ключевые слова (keywords)</p>
            </td>
        </tr>
    <?php
}
/* Сохранение данных в БД */
add_action('edited_product_cat', 'mayak_save_meta_product_cat');
add_action('create_product_cat', 'mayak_save_meta_product_cat');
function mayak_save_meta_product_cat($term_id){
    if (!isset($_POST['mayak']) || !is_array($_POST['mayak']))
        return;
    $mayak = array_map('trim', $_POST['mayak']);
    foreach($mayak as $key => $value){
        if(empty($value)){
            delete_term_meta($term_id, $key);
            continue;
        }
        update_term_meta($term_id, $key, $value);
    }
    return $term_id;
}
/* Вывод title для категорий товаров */
add_filter('single_term_title', 'mayak_filter_single_cat_title', 10, 1);
add_filter( 'single_term_title', 'mayak_poduct_cat_title', 10, 1);
function mayak_filter_single_cat_title( $title = '' ) {
    $obj = get_queried_object();
    if ( ! $obj || empty( $obj->term_id ) ) {
        return $title;
    }
    return get_term_meta ($obj->term_id, 'title', true);
}
function mayak_poduct_cat_title($pct){
    if(empty($pct)){
        $obj = get_queried_object();
        $pct = ( $obj && isset( $obj->name ) ) ? $obj->name : '';
    }
    return $pct;
}
/* Заголовок h1 для категорий товаров Woocommerce */
if ( isset( $_SERVER['REQUEST_URI'] ) && false !== strpos( $_SERVER['REQUEST_URI'], '/product-category/' ) )
add_filter ( 'virtue_woocommerce_page_title_left' , 'mayak_woocommerce_product_cat_h1' , 10 , 2 );
function mayak_product_cat_h1(){
    $pch = get_term_meta (get_queried_object()->term_id, 'h1', true);
    if(empty($pch)){
       echo '<h1 class="woocommerce-products-header__title page-title">'.get_queried_object()->name.'</h1>';
    }
    else
    	echo '<h1 class="woocommerce-products-header__title page-title">'.$pch.'</h1>';
}
function mayak_woocommerce_product_cat_h1(){
    return  mayak_product_cat_h1();
}
/* Вывод description для категорий товаров */
add_action('wp_head', 'mayak_description_product_cat', 1, 1);
function mayak_description_product_cat(){
    if(is_product_category()){
    $pcd = get_term_meta (get_queried_object()->term_id, 'description', true);
    if(!empty($pcd)){
    $meta = '<meta name="description"  content="'.esc_attr($pcd).'"/>'."\n";
    }
    else {
       $pcd = wp_filter_nohtml_kses(mb_substr(category_description(), 0, 280));
       $meta = '<meta name="description"  content="'.esc_attr($pcd).'"/>'."\n";
    }
    echo $meta;
    }
}


// Заменяем стоимость нулевой цены словом
add_filter( 'woocommerce_get_price_html', 'product_price_free_zero_empty', 100, 2 );
function product_price_free_zero_empty( $price, $product ){
	if ( '' === $product->get_price() || 0 == $product->get_price() ) {
	    $price = '<span class="woocommerce-Price-amount amount">Дізнайтеся ціну</span>';
	}
	return $price;
}


// Товары, которых нет в наличии, в WooCommerce показывать в конце списка
class iWC_Orderby_Stock_Status {
public function __construct() {
    if (in_array('woocommerce/woocommerce.php', apply_filters('active_plugins', get_option('active_plugins')))) {
        add_filter('posts_clauses', array($this, 'order_by_stock_status'), 2000);
    }
}
public function order_by_stock_status($posts_clauses) {
    global $wpdb;
    if (is_woocommerce() && (is_shop() || is_product_category() || is_product_tag())) {
        $posts_clauses['join'] .= " INNER JOIN $wpdb->postmeta istockstatus ON ($wpdb->posts.ID = istockstatus.post_id) ";
        $posts_clauses['orderby'] = " istockstatus.meta_value ASC, " . $posts_clauses['orderby'];
        $posts_clauses['where'] = " AND istockstatus.meta_key = '_stock_status' AND istockstatus.meta_value <> '' " . $posts_clauses['where'];
    }
    return $posts_clauses;
    }
}
new iWC_Orderby_Stock_Status;


// надпись на кнопке "Добавить в корзину" -> "Купити" (на языке страницы)
add_filter( 'woocommerce_product_single_add_to_cart_text', 'woo_new_text_for_butt_cart' );
function woo_new_text_for_butt_cart() {
   $lang  = function_exists( 'pll_current_language' ) ? pll_current_language() : 'uk';
   $texts = array( 'uk' => 'Купити', 'ru' => 'Купить', 'en' => 'Buy', 'cs' => 'Koupit' );
   return isset( $texts[ $lang ] ) ? $texts[ $lang ] : $texts['uk'];
}


// изменить количество товаров на странице интернет магазина WooCommerce
// PHP 8: create_function() удалена, используем анонимную функцию
add_filter( 'loop_shop_per_page', function ( $cols ) { return 24; }, 20 );



// Woocommerce pagination - prevent 301 redirect on page 1
add_filter('paginate_links', function($link) {
    $pos = strpos($link, 'page/1');
    if($pos !== false) {
        $link = substr($link, 0, $pos);
    }
    return $link;
});

/* woocommerce custom */



// отключить обновления темы
function remove_theme_updates($value) {
  return null;
}
add_filter('site_transient_update_themes', 'remove_theme_updates');



/**
 * Замена ID выводимой формы для плагина Polylang
 *
 * @sourcecode    https://wpruse.ru/my-plugins/art-woocommerce-order-one-click/
 * @author        Artem Abramovich
 * @testedwith    WC 3.6
 *
 * @param int $selected_form_id ID формы из настроек
 *
 * @return int
 */
function awooc_change_form_id_to_polylang( $selected_form_id ) {

	if ( 'uk' === pll_current_language() ) {
		$form_id = (int) 9465; // ID формы
	} elseif ( 'ru' === pll_current_language() ) {
		$form_id = (int) 9156; // ID формы
	} else {
		$form_id = $selected_form_id;
	}

	return $form_id;
}
add_filter( 'awooc_selected_form_id', 'awooc_change_form_id_to_polylang' );



// Check if SSL
add_action('init', 'redirect_http_to_https');
function redirect_http_to_https(){
	if( is_ssl() ) return;
	if ( 0 === strpos($_SERVER['REQUEST_URI'], 'http') )
		wp_redirect( set_url_scheme( $_SERVER['REQUEST_URI'], 'https' ), 301 );
	else
		wp_redirect( 'https://' . $_SERVER['HTTP_HOST'] . $_SERVER['REQUEST_URI'], 301 );
	exit;
}


//
//
add_filter( 'use_widgets_block_editor', '__return_false' );



/**
 * Скрывает столбец «Ціна» в таблице на странице /nasinnia-kukurudzy-tsina/
 * для посетителей из Чехии. Для остальных стран ограничений нет.
 */
function mais_cz_hide_price_column() {

    if ( is_admin() || ! is_page( 'nasinnia-kukurudzy-tsina' ) ) {
        return;
    }

    // Порядковый номер столбца «Ціна» для CSS-скрытия: № (1), Назва (2), ФАО (3), Ціна (4), Додатково (5).
    $col = 4;

    // Через сколько секунд CSS сам покажет столбец, если страна так и не определилась.
    $failsafe = 3;

    $config = [
        'country'     => 'CZ',
        'priceHeader' => 'Ціна',          // заголовок столбца для JS-поиска
        'timeout'     => 2500,            // мс на один гео-сервис
        'ttl'         => DAY_IN_SECONDS,  // срок хранения страны в localStorage (сек)
    ];
    ?>
    <style id="mais-geo-price-css">
        /* 1. По умолчанию столбец скрыт (место сохраняется). Через $failsafe секунд CSS сам его покажет. */
        .kb-table > tbody > tr > :nth-child(<?php echo (int) $col; ?>),
        .kb-table > thead > tr > :nth-child(<?php echo (int) $col; ?>) {
            visibility: hidden;
            animation: mais-geo-price-reveal 0s linear <?php echo (int) $failsafe; ?>s forwards;
        }
        @keyframes mais-geo-price-reveal {
            to { visibility: visible; }
        }

        /* 2. Не Чехия: столбец показывается сразу. */
        html.mais-geo-ok .kb-table > tbody > tr > :nth-child(<?php echo (int) $col; ?>),
        html.mais-geo-ok .kb-table > thead > tr > :nth-child(<?php echo (int) $col; ?>) {
            visibility: visible;
            animation: none;
        }

        /* 3. Чехия: столбец полностью убран. */
        html.mais-geo-cz .kb-table > tbody > tr > :nth-child(<?php echo (int) $col; ?>),
        html.mais-geo-cz .kb-table > thead > tr > :nth-child(<?php echo (int) $col; ?>) {
            display: none !important;
        }
    </style>
    <script data-cfasync="false" data-no-optimize="1" data-no-defer="1" data-no-minify="1" nowprocket>
    (function () {
        var cfg     = <?php echo wp_json_encode( $config ); ?>,
            key     = 'geo_iso',
            root    = document.documentElement,
            decided = false;

        var providers = [
            {   // Работает, если сайт за Cloudflare (тот же домен, без CORS)
                url: '/cdn-cgi/trace',
                parse: function (text) {
                    var m = /(?:^|\n)loc=([A-Za-z]{2})/.exec(text);
                    return m && m[1];
                }
            },
            {
                url: 'https://api.sypexgeo.net/json/',
                parse: function (text) {
                    var d = JSON.parse(text);
                    return d && d.country && d.country.iso;
                }
            },
            {
                url: 'https://api.country.is/',
                parse: function (text) {
                    var d = JSON.parse(text);
                    return d && d.country;
                }
            },
            {
                url: 'https://ipwho.is/',
                parse: function (text) {
                    var d = JSON.parse(text);
                    return d && d.country_code;
                }
            }
        ];

        // Резервный способ: ищет столбец по тексту заголовка и скрывает его ячейки напрямую.
        // table.rows не включает строки вложенных таблиц, поэтому они не затрагиваются.
        function hideByHeader() {
            var tables = document.querySelectorAll('table'), t, r, i, idx, cells, cell;
            for (t = 0; t < tables.length; t++) {
                if (!tables[t].rows.length) { continue; }
                cells = tables[t].rows[0].cells;
                idx = -1;
                for (i = 0; i < cells.length; i++) {
                    if ((cells[i].textContent || '').replace(/\s+/g, ' ').trim() === cfg.priceHeader) {
                        idx = i;
                        break;
                    }
                }
                if (idx === -1) { continue; }
                for (r = 0; r < tables[t].rows.length; r++) {
                    cell = tables[t].rows[r].cells[idx];
                    if (cell) { cell.style.setProperty('display', 'none', 'important'); }
                }
            }
        }

        function applyCz() {
            hideByHeader();
            if (document.readyState === 'loading') {
                document.addEventListener('DOMContentLoaded', hideByHeader);
            }
            window.addEventListener('load', hideByHeader);
        }

        function decide(iso) {
            if (decided) { return; }
            decided = true;
            if (iso === cfg.country) {
                root.classList.add('mais-geo-cz');
                applyCz();
            } else {
                root.classList.add('mais-geo-ok');
            }
            if (window.console && /[?&]geo_debug=1(?:&|$)/.test(window.location.search)) {
                console.log('[mais-geo] country:', iso, '| cz:', iso === cfg.country);
            }
        }

        function validIso(iso) {
            iso = String(iso || '').toUpperCase();
            return /^[A-Z]{2}$/.test(iso) && iso !== 'XX' ? iso : '';
        }

        function save(iso) {
            try {
                localStorage.setItem(key, JSON.stringify({
                    iso: iso,
                    exp: Date.now() + cfg.ttl * 1000
                }));
            } catch (e) {}
        }

        function tryProvider(i) {
            if (decided || i >= providers.length) { return; }

            var p        = providers[i],
                ctrl     = window.AbortController ? new AbortController() : null,
                finished = false,
                timer;

            function next() {
                if (finished) { return; }
                finished = true;
                clearTimeout(timer);
                tryProvider(i + 1);
            }

            timer = setTimeout(function () {
                if (ctrl) { ctrl.abort(); }
                next();
            }, cfg.timeout);

            fetch(p.url, ctrl ? { signal: ctrl.signal, cache: 'no-store' } : { cache: 'no-store' })
                .then(function (r) {
                    if (!r.ok) { throw new Error('http'); }
                    return r.text();
                })
                .then(function (text) {
                    var iso = validIso(p.parse(text));
                    if (!iso) { throw new Error('iso'); }
                    if (finished) { return; }
                    finished = true;
                    clearTimeout(timer);
                    save(iso);
                    decide(iso);
                })
                .catch(next);
        }

        // 0. Тест: ?geo_test=CZ или ?geo_test=UA (работает для всех, ничего не сохраняет)
        var t = /[?&]geo_test=([A-Za-z]{2})(?:&|$)/.exec(window.location.search);
        if (t) { return decide(t[1].toUpperCase()); }

        // 1. Кэш
        try {
            var cached = JSON.parse(localStorage.getItem(key) || 'null');
            if (cached && cached.exp > Date.now() && validIso(cached.iso)) {
                return decide(cached.iso);
            }
        } catch (e) {}

        // 2. Гео-сервисы
        if (window.fetch && window.Promise) {
            tryProvider(0);
        }
    })();
    </script>
    <?php
}
add_action( 'wp_head', 'mais_cz_hide_price_column', 1 );


add_action( 'kadence_mobile_header_before_items', 'custom_add_mobile_lang' );
function custom_add_mobile_lang() {
	echo '<!-- outputs a list of languages names -->
	<ul class="lang-switcher">';
	pll_the_languages( array( 'dropdown' => 1 ) );
	echo '</ul>';
}

/**
 * SEO: noindex + виключення з карти сайту Yoast для службових сторінок WooCommerce
 * (кошик, оформлення, кабінет, магазин та їх копії) і кількох окремих сторінок.
 */
function mais_seo_noindex_ids() {
	return array(
		11513, // Kukorica DMS Praim (угорська сторінка)
		4191,  // HTML-мапа сайту
		10752, // Повна версія меню сайта
		10964, // Basket (кошик)
		11656, 11657, 11658, // cs: košík, pokladna, můj účet
		11997, // meet
		12391, // vrozhai (QR-сторінка)
		12388, // Врожайність гібридів кукурудзи (QR-сторінка)
		5168,  // День кукурудзи 2018
		9401,  // Кукурудза 2020
		11532, // Kukorica vetőmag (угорська)
		8522,  // Оплата и доставка (російською в українському розділі)
		5247,  // Компания МАИС приглашает на выставки (2018, російською)
		4316,  // Семена подсолнечника (російською в українському розділі)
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

/* =========================================================================
 * Опис гібрида з готового HTML-файлу.
 * Файл кладеться в тему: wp-content/themes/virtue_premium-child/hybrids/<slug>.html
 * В описі товару пишеться лише шорткод: [mais_hybrid slug="epos"]
 * Візуальний редактор WordPress не може зіпсувати іконки й оформлення.
 * ========================================================================= */
add_shortcode( 'mais_hybrid', function ( $atts ) {
	$a    = shortcode_atts( array( 'slug' => '' ), $atts );
	$slug = sanitize_key( $a['slug'] );
	if ( '' === $slug ) {
		return '';
	}
	$file = get_stylesheet_directory() . '/hybrids/' . $slug . '.html';
	if ( ! is_readable( $file ) ) {
		return '';
	}
	return file_get_contents( $file );
} );

/* =========================================================================
 * Сторінка гібрида у вигляді лендингу (варіант Б).
 * Для товарів зі списку нижче: замість стандартного верху WooCommerce
 * (фото, назва, ціна) — фірмовий банер на всю ширину, під ним кнопки
 * «Купити в 1 клік» і дзвінок, далі опис без вкладки «Опис».
 * Файли: wp-content/themes/virtue_premium-child/hybrids/<slug>-hero.html (банер)
 *        і <slug>.html (опис, в товарі — шорткод [mais_hybrid slug="<slug>"]).
 * Новий гібрид = новий рядок у списку + два файли.
 * ========================================================================= */
function mais_landing_map() {
	return array(
		13021 => 'epos', // ДМС Епос
	);
}

function mais_landing_slug( $product_id ) {
	$map  = mais_landing_map();
	$slug = isset( $map[ $product_id ] ) ? $map[ $product_id ] : '';
	if ( '' === $slug || ! is_readable( get_stylesheet_directory() . '/hybrids/' . $slug . '-hero.html' ) ) {
		return '';
	}
	return $slug;
}

add_action( 'wp', function () {
	if ( ! function_exists( 'is_product' ) || ! is_product() ) {
		return;
	}
	$id   = get_queried_object_id();
	$slug = mais_landing_slug( $id );
	if ( '' === $slug ) {
		return;
	}

	add_filter( 'body_class', function ( $classes ) {
		$classes[] = 'mais-landing';
		return $classes;
	} );

	// Банер — над товаром.
	add_action( 'woocommerce_before_single_product', function () use ( $slug ) {
		echo file_get_contents( get_stylesheet_directory() . '/hybrids/' . $slug . '-hero.html' );
	}, 20 );

	// Стандартний верх: прибираємо фото, назву (H1 є в банері), ціну, короткий опис, мета.
	remove_action( 'woocommerce_before_single_product_summary', 'woocommerce_show_product_sale_flash', 10 );
	remove_action( 'woocommerce_before_single_product_summary', 'woocommerce_show_product_images', 20 );
	remove_action( 'woocommerce_single_product_summary', 'woocommerce_template_single_title', 5 );
	remove_action( 'woocommerce_single_product_summary', 'woocommerce_template_single_rating', 10 );
	remove_action( 'woocommerce_single_product_summary', 'woocommerce_template_single_price', 10 );
	remove_action( 'woocommerce_single_product_summary', 'woocommerce_template_single_excerpt', 20 );
	remove_action( 'woocommerce_single_product_summary', 'woocommerce_template_single_meta', 40 );
	remove_action( 'woocommerce_single_product_summary', 'woocommerce_template_single_sharing', 50 );

	// Поруч із «Купити в 1 клік» — кнопка дзвінка.
	add_action( 'woocommerce_single_product_summary', function () {
		echo '<a class="mais-call" href="tel:0800302215">☎ 0 800 30-22-15</a>'
			. '<span class="mais-call-note">безкоштовно по Україні</span>';
	}, 35 );

	// Опис — одразу, без вкладки «Опис».
	add_filter( 'woocommerce_product_tabs', function ( $tabs ) {
		unset( $tabs['description'] );
		return $tabs;
	}, 98 );
	add_action( 'woocommerce_after_single_product_summary', function () use ( $id ) {
		echo '<div class="mais-landing-content">' . apply_filters( 'the_content', get_post_field( 'post_content', $id ) ) . '</div>';
	}, 5 );

	add_action( 'wp_head', function () {
		$f = esc_url( get_stylesheet_directory_uri() . '/hybrids/fonts/montserrat-800-' );
		echo '<link rel="preload" href="' . $f . 'cyrillic.woff2" as="font" type="font/woff2" crossorigin>';
		echo '<style id="mais-landing-css">
.mais-landing .product-img-case,.mais-landing .product_title,.mais-landing .summary .price,.mais-landing .product_meta{display:none!important}
.mais-landing .product-summary-case{width:100%!important;float:none!important}
.mais-landing .summary{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:-12px 0 28px}
.mais-landing .summary form.cart{margin:0!important}
.mais-landing .summary .awooc-custom-order{background:#0b3b29!important;color:#fff!important;border:0!important;border-radius:30px!important;padding:14px 28px!important;font:800 20px/1.2 "Mais Montserrat",Montserrat,Arial,sans-serif!important;text-transform:none!important}
.mais-landing .mais-call{display:inline-block;background:#f2c200;color:#0b3b29!important;border-radius:30px;padding:12px 26px;font:800 20px/1.2 "Mais Montserrat",Montserrat,Arial,sans-serif;text-decoration:none!important}
.mais-landing .mais-call-note{font-size:13px;color:#555}
</style>';
	} );
} );


/* =========================================================================
 * Шрифт Mais Montserrat (ExtraBold) + оформлення вікна «Купити в 1 клік».
 * Файли шрифту: wp-content/themes/virtue_premium-child/hybrids/fonts/
 * Лише CSS: сама форма (Contact Form 7 №9465) і доставка заявок не змінюються.
 * ========================================================================= */
add_action( 'wp_head', function () {
	if ( ! function_exists( 'is_woocommerce' ) || ! is_woocommerce() ) return;
	$f   = esc_url( get_stylesheet_directory_uri() . '/hybrids/fonts/montserrat-800-' );
	$css = <<<'CSS'
@font-face{font-family:"Mais Montserrat";font-style:normal;font-weight:800;font-display:swap;src:url(%F%cyrillic-ext.woff2) format("woff2");unicode-range:U+0460-052F,U+1C80-1C8A,U+20B4,U+2DE0-2DFF,U+A640-A69F,U+FE2E-FE2F}
@font-face{font-family:"Mais Montserrat";font-style:normal;font-weight:800;font-display:swap;src:url(%F%cyrillic.woff2) format("woff2");unicode-range:U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116}
@font-face{font-family:"Mais Montserrat";font-style:normal;font-weight:800;font-display:swap;src:url(%F%latin.woff2) format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
.blockMsgAwooc{max-width:460px!important;border-radius:22px!important;box-shadow:0 20px 60px rgba(0,0,0,.35)!important;overflow:hidden auto!important;text-align:left!important}
.blockMsgAwooc .awooc-close{position:absolute;top:14px;right:14px;z-index:3;width:34px;height:34px;border-radius:50%;background:rgba(255,255,255,.15);color:#fff;font:400 26px/34px Arial,sans-serif;text-align:center;cursor:pointer;transition:background .2s}
.blockMsgAwooc .awooc-close:hover{background:rgba(255,255,255,.3)}
.blockMsgAwooc .awooc-popup-inner{padding:0!important}
.blockMsgAwooc .awooc-popup-title{position:relative;overflow:hidden;margin:0!important;padding:30px 60px 26px 28px!important;background:#0b3b29;color:#fff!important;font:800 28px/1.15 "Mais Montserrat",Montserrat,Arial,sans-serif!important;text-align:left!important;border-top:6px solid #c4d40f}
.blockMsgAwooc .awooc-popup-title:before{content:"Замовлення насіння";display:block;margin-bottom:6px;color:#c4d40f;font:700 12px/1.2 Verdana,Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase}
.blockMsgAwooc .awooc-popup-title:after{content:"Залиште номер — менеджер передзвонить, підкаже густоту для вашого регіону й порахує вартість.";display:block;margin-top:10px;color:#e8f0ea;font:400 14px/1.45 Verdana,Arial,sans-serif;letter-spacing:0;text-transform:none}
html[lang^="ru"] .blockMsgAwooc .awooc-popup-title:before{content:"Заказ семян"}
html[lang^="ru"] .blockMsgAwooc .awooc-popup-title:after{content:"Оставьте номер — менеджер перезвонит, подскажет густоту для вашего региона и рассчитает стоимость."}
.blockMsgAwooc .awooc-col-wrap{display:block!important;margin:0!important;padding:24px 28px 8px;background:#fff}
.blockMsgAwooc .awooc-col{width:100%!important;max-width:100%!important;flex:none!important;padding:0!important}
.blockMsgAwooc .columns-left:empty,.blockMsgAwooc .awooc-popup-price:empty,.blockMsgAwooc .awooc-popup-qty:empty{display:none!important}
.blockMsgAwooc .wpcf7-form p{margin:0!important}
.blockMsgAwooc .wpcf7-form br,.blockMsgAwooc .awooc-hidden-data{display:none!important}
.blockMsgAwooc .wpcf7-form-control-wrap{display:block;margin:0 0 12px}
.blockMsgAwooc input.wpcf7-text{width:100%!important;height:54px;box-sizing:border-box;padding:0 16px 0 50px!important;border:2px solid #d6d9d4!important;border-radius:14px!important;background:#f5f7f2 no-repeat 16px 50%/20px!important;color:#1d2b22!important;font:400 17px/1 Verdana,Arial,sans-serif!important;box-shadow:none!important;transition:border-color .2s,background-color .2s}
.blockMsgAwooc input.wpcf7-tel{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%230b3b29'%3E%3Cpath d='M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z'/%3E%3C/svg%3E")!important}
.blockMsgAwooc input[name="awooc-text"]{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%230b3b29'%3E%3Cpath d='M12 12a4.5 4.5 0 1 0 0-9 4.5 4.5 0 0 0 0 9zm0 2c-3.3 0-9 1.7-9 5v2h18v-2c0-3.3-5.7-5-9-5z'/%3E%3C/svg%3E")!important}
.blockMsgAwooc input.wpcf7-text:focus{outline:0;border-color:#c4d40f!important;background-color:#fff!important;box-shadow:0 0 0 4px rgba(196,212,15,.25)!important}
.blockMsgAwooc input.wpcf7-text::placeholder{color:#7a857d;opacity:1}
.blockMsgAwooc .wpcf7-not-valid{border-color:#e30613!important}
.blockMsgAwooc .wpcf7-not-valid-tip{margin:4px 0 0 4px;color:#e30613;font-size:13px}
.blockMsgAwooc input.wpcf7-submit{display:block;width:100%!important;height:58px;margin:6px 0 0!important;border:0!important;border-radius:30px!important;background:#f2c200!important;color:#0b3b29!important;font:800 20px/1 "Mais Montserrat",Montserrat,Arial,sans-serif!important;text-transform:none!important;cursor:pointer;box-shadow:0 6px 0 #c99f00!important;transition:transform .1s,box-shadow .1s}
.blockMsgAwooc input.wpcf7-submit:hover{background:#ffd21a!important}
.blockMsgAwooc input.wpcf7-submit:active{transform:translateY(4px);box-shadow:0 2px 0 #c99f00!important}
.blockMsgAwooc .wpcf7-spinner{display:none}
.blockMsgAwooc .submitting .wpcf7-spinner{display:block;margin:10px auto 0}
.blockMsgAwooc .wpcf7-response-output:empty{display:none}
.blockMsgAwooc .wpcf7-response-output{margin:12px 0 0!important;border-radius:12px;font-size:14px;text-align:center}
.blockMsgAwooc .wpcf7 form.sent .wpcf7-response-output{border-color:#c4d40f!important;background:#f5f9d6}
.blockMsgAwooc .awooc-popup-inner:after{content:"або телефонуйте безкоштовно: 0 800 30-22-15";display:block;padding:14px 28px 24px;color:#555;font:400 13px/1.4 Verdana,Arial,sans-serif;text-align:center;background:linear-gradient(90deg,#e30613 0 60px,#c4d40f 60px) bottom/100% 6px no-repeat}
html[lang^="ru"] .blockMsgAwooc .awooc-popup-inner:after{content:"или звоните бесплатно: 0 800 30-22-15"}
@media (max-width:480px){.blockMsgAwooc{border-radius:18px!important}.blockMsgAwooc .awooc-popup-title{padding:24px 54px 20px 20px!important;font-size:24px!important}.blockMsgAwooc .awooc-col-wrap{padding:20px 20px 4px}}
CSS;
	echo '<style id="mais-popup-css">' . str_replace( '%F%', $f, $css ) . '</style>';
}, 20 );
