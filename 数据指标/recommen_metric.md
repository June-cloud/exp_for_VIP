set spark.sql.shuffle.partitions = 512;
set spark.sql.files.maxPartitionBytes = 36M;

CREATE TABLE IF NOT EXISTS temp_scene.ads_exp_ug_coupon_3ord_index
(
    exp_type STRING,
    platform_type STRING,
    channel BIGINT,
    three_order_type STRING,
    exp_id BIGINT,
    exp_group_id BIGINT,
    coupon_expose_uv BIGINT,
    coupon_expose_pv BIGINT,
    expose_limit DOUBLE,
    expose_offer DOUBLE,
    coupon_click_uv BIGINT,
    mid_coupon_expose_uv BIGINT,
    mid_coupon_click_uv BIGINT,
    mid_coupon_expose_pv BIGINT,
    mid_expose_limit DOUBLE,
    mid_expose_offer DOUBLE,
    uid_coupon_expose_uv BIGINT,
    uid_coupon_click_uv BIGINT,
    uid_coupon_expose_pv BIGINT,
    uid_expose_limit DOUBLE,
    uid_expose_offer DOUBLE,
    coupon_use_newuser_hmj BIGINT,
    coupon_use_newuser_hmj_pv BIGINT,
    use_limit DOUBLE,
    use_offer DOUBLE,
    coupon_use_user BIGINT,
    mid_use_coupon_uv BIGINT,
    mid_use_coupon_pv BIGINT,
    mid_use_limit DOUBLE,
    mid_use_offer DOUBLE,
    uid_use_coupon_uv BIGINT,
    uid_use_coupon_pv BIGINT,
    uid_use_limit DOUBLE,
    uid_use_offer DOUBLE,
    uv bigint,
    user_cnt bigint,
    user_cnt_hmj bigint,
    crowd_type string
)
PARTITIONED BY (dt STRING)
STORED AS ORC
TBLPROPERTIES (
    'direct-ec' = 'true',
    'last_modified_by' = 'hdfs',
    'orc.compress' = 'ZSTD'
);



insert overwrite temp_scene.ads_exp_ug_coupon_3ord_index partition(dt)
select a.exp_type
    ,platform_type   --单端还是双端
    ,case a.platform when 'app' then 1 when 'weixin' then 2 when 'all' then 3 end as channel
	,3ord_for_ord_type as three_order_type
    ,d.exp_id
    ,d.exp_group_id
    ,coalesce(coupon_expose_uv         ,0) as coupon_expose_uv                
    ,coalesce(coupon_expose_pv         ,0) as coupon_expose_pv                                       
    ,coalesce(expose_limit             ,0) as expose_limit                 
    ,coalesce(expose_offer             ,0) as expose_offer
    --双端的领券uv，用单端的。开窗获取
    ,max(coalesce(coupon_click_uv          ,0)) over(partition by a.exp_type,3ord_for_ord_type,d.exp_id,d.exp_group_id,crowd_type,a.dt order by 1 asc) as coupon_click_uv
    --,coalesce(coupon_click_uv          ,0) as coupon_click_uv                 
    ,coalesce(mid_coupon_expose_uv     ,0) as mid_coupon_expose_uv     
    --双端的领券uv，用单端的。开窗获取
    ,max(coalesce(mid_coupon_click_uv          ,0)) over(partition by a.exp_type,3ord_for_ord_type,d.exp_id,d.exp_group_id,crowd_type,a.dt order by 1 asc) as mid_coupon_click_uv       
    --,coalesce(mid_coupon_click_uv     ,0) as mid_coupon_click_uv                 
    ,coalesce(mid_coupon_expose_pv     ,0) as mid_coupon_expose_pv                 
    ,coalesce(mid_expose_limit         ,0) as mid_expose_limit                
    ,coalesce(mid_expose_offer         ,0) as mid_expose_offer                 
    ,coalesce(uid_coupon_expose_uv     ,0) as uid_coupon_expose_uv           
    --双端的领券uv，用单端的。开窗获取
    ,max(coalesce(uid_coupon_click_uv          ,0)) over(partition by a.exp_type,3ord_for_ord_type,d.exp_id,d.exp_group_id,crowd_type,a.dt order by 1 asc) as uid_coupon_click_uv  
    --,coalesce(uid_coupon_click_uv     ,0) as uid_coupon_click_uv                 
    ,coalesce(uid_coupon_expose_pv     ,0) as uid_coupon_expose_pv                 
    ,coalesce(uid_expose_limit         ,0) as uid_expose_limit                
    ,coalesce(uid_expose_offer         ,0) as uid_expose_offer                
    ,coalesce(coupon_use_newuser_hmj   ,0) as coupon_use_newuser_hmj                
    ,coalesce(coupon_use_newuser_hmj_pv,0) as coupon_use_newuser_hmj_pv                 
    ,coalesce(use_limit                ,0) as use_limit                  
    ,coalesce(use_offer                ,0) as use_offer                  
    ,coalesce(coupon_use_user          ,0) as coupon_use_user                
    ,coalesce(mid_use_coupon_uv        ,0) as mid_use_coupon_uv                
    ,coalesce(mid_use_coupon_pv        ,0) as mid_use_coupon_pv                
    ,coalesce(mid_use_limit            ,0) as mid_use_limit                
    ,coalesce(mid_use_offer            ,0) as mid_use_offer                
    ,coalesce(uid_use_coupon_uv        ,0) as uid_use_coupon_uv                
    ,coalesce(uid_use_coupon_pv        ,0) as uid_use_coupon_pv                
    ,coalesce(uid_use_limit            ,0) as uid_use_limit                
    ,coalesce(uid_use_offer            ,0) as uid_use_offer                
    ,coalesce(c.uv                     ,0) as uv            
    ,coalesce(c.user_cnt               ,0) as user_cnt 
    ,coalesce(c.user_cnt_hmj           ,0) as user_cnt_hmj
    ,crowd_type
    ,a.dt
from (
	select
         a.exp_type,a.dt,a.platform,groups.exp_group_id,3ord_for_ord_type,platform_type,crowd_type
        ,sum(coupon_expose_uv         ) as coupon_expose_uv                
        ,sum(coupon_expose_pv         ) as coupon_expose_pv                                       
        ,sum(expose_limit             ) as expose_limit                 
        ,sum(expose_offer             ) as expose_offer                
        ,sum(coupon_click_uv          ) as coupon_click_uv                 
        ,sum(mid_coupon_expose_uv     ) as mid_coupon_expose_uv             
		,sum(mid_coupon_click_uv     ) as mid_coupon_click_uv                 
        ,sum(mid_coupon_expose_pv     ) as mid_coupon_expose_pv                 
        ,sum(mid_expose_limit         ) as mid_expose_limit                
        ,sum(mid_expose_offer         ) as mid_expose_offer                 
        ,sum(uid_coupon_expose_uv     ) as uid_coupon_expose_uv         
		,sum(uid_coupon_click_uv     ) as uid_coupon_click_uv                      
        ,sum(uid_coupon_expose_pv     ) as uid_coupon_expose_pv                 
        ,sum(uid_expose_limit         ) as uid_expose_limit                
        ,sum(uid_expose_offer         ) as uid_expose_offer                
        ,sum(coupon_use_newuser_hmj   ) as coupon_use_newuser_hmj                
        ,sum(coupon_use_newuser_hmj_pv) as coupon_use_newuser_hmj_pv                 
        ,sum(use_limit                ) as use_limit                  
        ,sum(use_offer                ) as use_offer                  
        ,sum(coupon_use_user          ) as coupon_use_user                
        ,sum(mid_use_coupon_uv        ) as mid_use_coupon_uv                
        ,sum(mid_use_coupon_pv        ) as mid_use_coupon_pv                
        ,sum(mid_use_limit            ) as mid_use_limit                
        ,sum(mid_use_offer            ) as mid_use_offer                
        ,sum(uid_use_coupon_uv        ) as uid_use_coupon_uv                
        ,sum(uid_use_coupon_pv        ) as uid_use_coupon_pv                
        ,sum(uid_use_limit            ) as uid_use_limit                
        ,sum(uid_use_offer            ) as uid_use_offer 
    from (
	    select a.exp_type,a.group_id_list,b.*
        from temp.dws_exp_ug_log_detail_${dt} a
        join (
			----
			select 
				 a.dt
				,a.platform_type
				,a.platform
				,a.cookie_id
                ,crowd_type
				,3ord_for_ord_type
                ,sum(coupon_expose_uv         ) as coupon_expose_uv                
				,sum(coupon_expose_pv         ) as coupon_expose_pv                                       
				,sum(expose_limit             ) as expose_limit                 
				,sum(expose_offer             ) as expose_offer                
				,sum(coupon_click_uv          ) as coupon_click_uv                 
				,sum(mid_coupon_expose_uv     ) as mid_coupon_expose_uv            
				,sum(mid_coupon_click_uv     ) as mid_coupon_click_uv                 
				,sum(mid_coupon_expose_pv     ) as mid_coupon_expose_pv                 
				,sum(mid_expose_limit         ) as mid_expose_limit                
				,sum(mid_expose_offer         ) as mid_expose_offer                 
				,sum(uid_coupon_expose_uv     ) as uid_coupon_expose_uv           
				,sum(uid_coupon_click_uv     ) as uid_coupon_click_uv                 
				,sum(uid_coupon_expose_pv     ) as uid_coupon_expose_pv                 
				,sum(uid_expose_limit         ) as uid_expose_limit                
				,sum(uid_expose_offer         ) as uid_expose_offer                
			    ,sum(coupon_use_newuser_hmj   ) as coupon_use_newuser_hmj                
				,sum(coupon_use_newuser_hmj_pv) as coupon_use_newuser_hmj_pv                 
				,sum(use_limit                ) as use_limit                  
				,sum(use_offer                ) as use_offer                  
				,sum(coupon_use_user          ) as coupon_use_user                
				,sum(mid_use_coupon_uv        ) as mid_use_coupon_uv                
				,sum(mid_use_coupon_pv        ) as mid_use_coupon_pv                
				,sum(mid_use_limit            ) as mid_use_limit                
				,sum(mid_use_offer            ) as mid_use_offer                
				,sum(uid_use_coupon_uv        ) as uid_use_coupon_uv                
				,sum(uid_use_coupon_pv        ) as uid_use_coupon_pv                
				,sum(uid_use_limit            ) as uid_use_limit                
				,sum(uid_use_offer            ) as uid_use_offer     
            from (
				select 
					 'single' as platform_type
					,dt
					,platform
					,cookie_id
					,3ord_for_ord_type
					---所有券
					,count(distinct if(imp_flag=1,cookie_id,null)) as coupon_expose_uv --券曝光uv
					,count(distinct if(imp_flag=1,concat(cookie_id,coupon_no),null)) as coupon_expose_pv --券曝光pv
					,sum(if(imp_flag=1,use_limit,0)) as expose_limit --券曝光门槛
					,sum(if(imp_flag=1,offer,0)) as expose_offer --券曝光优惠力度
					,count(distinct if(click_flag=1,cookie_id,null)) as coupon_click_uv --券领取uv
					--mid券
					,count(distinct case when send_type='人工兜底券' and imp_flag=1 then cookie_id else null end ) as mid_coupon_expose_uv --mid曝光uv
					,count(distinct case when send_type='人工兜底券' and click_flag=1 then cookie_id else null end ) as mid_coupon_click_uv --mid领券uv
					,count(distinct case when send_type='人工兜底券' and imp_flag=1 then concat(cookie_id,coupon_no) else null end ) as mid_coupon_expose_pv ----mid券曝光pv
					,sum(case when send_type='人工兜底券' and imp_flag=1 then use_limit else 0 end ) as mid_expose_limit --mid券曝光门槛
					,sum(case when send_type='人工兜底券' and imp_flag=1 then offer else 0 end ) as mid_expose_offer --mid券曝光优惠力度
					--uid券
					,count(distinct case when send_type='算法券' and imp_flag=1 then cookie_id else null end ) as uid_coupon_expose_uv --uid曝光uv
					,count(distinct case when send_type='算法券' and click_flag=1 then cookie_id else null end ) as uid_coupon_click_uv --uid领券uv
					,count(distinct case when send_type='算法券' and imp_flag=1 then concat(cookie_id,coupon_no) else null end ) as uid_coupon_expose_pv ----uid券曝光pv
					,sum(case when send_type='算法券' and imp_flag=1 then use_limit else 0 end ) as uid_expose_limit --uid券曝光门槛
					,sum(case when send_type='算法券' and imp_flag=1 then offer else 0 end ) as uid_expose_offer --uid券曝光优惠力度
					--用券
					,0 as coupon_use_newuser_hmj --用券新客数（含马甲）
					,0 as coupon_use_newuser_hmj_pv --券使用PV（含马甲）
					,0 as use_limit --用券门槛
					,0 as use_offer --用券消耗
					,0 as coupon_use_user --用券客户数（总用券uv）
					--mid券
					,0 as mid_use_coupon_uv --mid用券uv
					,0 as mid_use_coupon_pv --mid用券PV
					,0 as mid_use_limit --mid用券门槛
					,0 as mid_use_offer --mid用券消耗
					--uid券
					,0 as uid_use_coupon_uv --uid用券uv
					,0 as uid_use_coupon_pv --uid用券PV
					,0 as uid_use_limit --uid用券门槛
					,0 as uid_use_offer --uid用券消耗
				from 
				(
					select 
						platform
						,cookie_id
						,coupon_no
						,`3ord_for_ord_type` ----第N单可用（三单礼业务专用）
						,`3ord_send_type` as send_type    ----派券方式（三单礼业务专用）
						,buy as use_limit
						,offer
						,max(if(action_type='expose',1,0)) as imp_flag
						,max(if(action_type='click',1,0)) as click_flag
						,dt
					from vipst_temp_mobile.dws_user_growth_coupon_d 
					where dt between get_dt_date('${dt}',-89) and '${dt}'
					and action_type in ('expose','click') and platform in ('app','weixin')
					and is_3ord_coupon='三单礼' 
					group by platform,cookie_id,coupon_no,3ord_for_ord_type,3ord_send_type,use_limit,offer,dt
				) a
				group by platform,`3ord_for_ord_type`,cookie_id,dt
				union all
				select 
					'single' as platform_type
					,a.dt
					,a.platform
					,a.cookie_id
					,a.3ord_for_ord_type
					--曝光和点击
					,0 as coupon_expose_uv --券曝光uv
					,0 as coupon_expose_pv --券曝光pv
					,0 as expose_limit --券曝光门槛
					,0 as expose_offer --券曝光优惠力度
					,0 as coupon_click_uv --券领取uv
					--mid券
					,0 as mid_coupon_expose_uv --mid曝光uv
                    ,0 as mid_coupon_click_uv
					,0 as mid_coupon_expose_pv ----mid券曝光pv
					,0 as mid_expose_limit --mid券曝光门槛
					,0 as mid_expose_offer --mid券曝光优惠力度
					--uid券
					,0 as uid_coupon_expose_uv --uid曝光uv
                    ,0 as uid_coupon_click_uv
					,0 as uid_coupon_expose_pv ----uid券曝光pv
					,0 as uid_expose_limit --uid券曝光门槛
					,0 as uid_expose_offer --uid券曝光优惠力度
					--所有券
					,count(distinct if(b.is_newuser_hmj=1,a.user_id,null)) as coupon_use_newuser_hmj --用券新客数（含马甲）
					,count(distinct if(b.is_newuser_hmj=1,concat(a.user_id,a.coupon_no),null)) as coupon_use_newuser_hmj_pv --券使用PV（含马甲）
					,sum(a.use_limit) as use_limit --用券门槛
					,sum(a.offer) as use_offer --用券消耗
					,count(distinct a.user_id) as coupon_use_user --用券客户数（总用券uv）
					--mid券
					,count(distinct if(a.send_type='人工兜底券',a.user_id,null)) as mid_use_coupon_uv --mid用券uv
					,count(distinct if(a.send_type='人工兜底券',concat(a.user_id,a.coupon_no),null)) as mid_use_coupon_pv --mid用券PV
					,sum(if(a.send_type='人工兜底券',a.use_limit,0)) as mid_use_limit --mid用券门槛
					,sum(if(a.send_type='人工兜底券',a.offer,0)) as mid_use_offer --mid用券消耗
					--uid券
					,count(distinct if(a.send_type='算法券',a.user_id,null)) as uid_use_coupon_uv --uid用券uv
					,count(distinct if(a.send_type='算法券',concat(a.user_id,a.coupon_no),null)) as uid_use_coupon_pv --uid用券PV
					,sum(if(a.send_type='算法券',a.use_limit,0)) as uid_use_limit --uid用券门槛
					,sum(if(a.send_type='算法券',a.offer,0)) as uid_use_offer --uid用券消耗
				from
				(
					select
						platform
						,3ord_for_ord_type
						,3ord_send_type as send_type    ----派券方式（三单礼业务专用）
						,user_id
						,cookie_id
						,coupon_no
						,parent_sn
						,sum(ft_buy) as use_limit
						,sum(ft_offer) as offer
						,dt
					from vipst_temp_mobile.dws_user_growth_coupon_d
					where dt between get_dt_date('${dt}',-89) and '${dt}'
					and action_type ='use'
					and platform in ('app','weixin')
					and is_3ord_coupon='三单礼' 
					group by platform,3ord_for_ord_type,3ord_send_type,user_id,cookie_id,coupon_no,parent_sn,dt
				) a
				left join (
					select dt,platform,user_id,is_newuser_hmj
					from vipst_temp_mobile.dws_user_quiettags_user_d
					where dt between get_dt_date('${dt}',-89) and '${dt}'
				) b on a.dt=b.dt and a.platform=b.platform and a.user_id=b.user_id
				group by a.platform,a.3ord_for_ord_type,a.dt,a.cookie_id
				union all
				select 
					'double' as platform_type
					,a.dt
					,'all' as platform
					,b.cookie_id
					,a.3ord_for_ord_type
					--曝光和点击
					,0 as coupon_expose_uv --券曝光uv
					,0 as coupon_expose_pv --券曝光pv
					,0 as expose_limit --券曝光门槛
					,0 as expose_offer --券曝光优惠力度
					,0 as coupon_click_uv --券领取uv
					--mid券
					,0 as mid_coupon_expose_uv --mid曝光uv
                    ,0 as mid_coupon_click_uv
					,0 as mid_coupon_expose_pv ----mid券曝光pv
					,0 as mid_expose_limit --mid券曝光门槛
					,0 as mid_expose_offer --mid券曝光优惠力度
					--uid券
					,0 as uid_coupon_expose_uv --uid曝光uv
                    ,0 as uid_coupon_click_uv
					,0 as uid_coupon_expose_pv ----uid券曝光pv
					,0 as uid_expose_limit --uid券曝光门槛
					,0 as uid_expose_offer --uid券曝光优惠力度
					--所有券
					,count(distinct if(a.is_newuser_hmj=1,a.user_id,null)) as coupon_use_newuser_hmj --用券新客数（含马甲）
					,count(distinct if(a.is_newuser_hmj=1,concat(a.user_id,a.coupon_no),null)) as coupon_use_newuser_hmj_pv --券使用PV（含马甲）
					,sum(a.use_limit) as use_limit --用券门槛
					,sum(a.offer) as use_offer --用券消耗
					,count(distinct a.user_id) as coupon_use_user --用券客户数（总用券uv）
					--mid券
					,count(distinct if(a.send_type='人工兜底券',a.user_id,null)) as mid_use_coupon_uv --mid用券uv
					,count(distinct if(a.send_type='人工兜底券',concat(a.user_id,a.coupon_no),null)) as mid_use_coupon_pv --mid用券PV
					,sum(if(a.send_type='人工兜底券',a.use_limit,0)) as mid_use_limit --mid用券门槛
					,sum(if(a.send_type='人工兜底券',a.offer,0)) as mid_use_offer --mid用券消耗
					--uid券
					,count(distinct if(a.send_type='算法券',a.user_id,null)) as uid_use_coupon_uv --uid用券uv
					,count(distinct if(a.send_type='算法券',concat(a.user_id,a.coupon_no),null)) as uid_use_coupon_pv --uid用券PV
					,sum(if(a.send_type='算法券',a.use_limit,0)) as uid_use_limit --uid用券门槛
					,sum(if(a.send_type='算法券',a.offer,0)) as uid_use_offer --uid用券消耗
				from
				(
					select   
					     user_id 
						,is_newuser_hmj
						,parent_sn
						,coupon_no
						,coupon_sn
						,3ord_for_ord_type
						,3ord_send_type as send_type
						,sum(ft_buy) as use_limit
						,sum(ft_offer) as offer
						,dt
					from  vipst_temp_mobile.dws_user_double_use_coupon_d a
					where dt between get_dt_date('${dt}',-89) and '${dt}'
					and is_3ord_coupon='三单礼' 
					group by user_id,is_newuser_hmj,parent_sn,coupon_no,coupon_sn,3ord_for_ord_type,3ord_send_type,dt
				) a
				join (
					select distinct dt,user_id,last_time_mid as cookie_id
					from vipscene.dim_user
					where dt between get_dt_date('${dt}',-89) and '${dt}'
				) b on a.dt=b.dt and a.user_id=b.user_id
				group by a.3ord_for_ord_type,a.dt,b.cookie_id,a.dt
		    ) a
            join (
                select
                     dt
                    ,cookie_id
                    ,if(crowd_type='newuser','AB',if(crowd_type='30d_newuser','30d_newuser','other')) as crowd_type
                from vipst_temp_mobile.dws_newuser_cookie_d
                where dt between get_dt_date('${dt}',-89) and '${dt}'
                and platform in ('app','weixin')
                and case when crowd_type='newuser' then (abc_type like '%A%' or abc_type like '%B%') --新客卡AB
                        when crowd_type='30d_newuser' then 1=1 end--30日新客不用卡
                group by dt,cookie_id,if(crowd_type='newuser','AB',if(crowd_type='30d_newuser','30d_newuser','other'))
            ) user_label on a.dt = user_label.dt and a.cookie_id = user_label.cookie_id
		    group by a.dt,a.platform,a.cookie_id,3ord_for_ord_type,platform_type,crowd_type
        ) b on a.mid = b.cookie_id and a.dt = b.dt
	) a
    lateral view explode(split(a.group_id_list,',')) groups as exp_group_id
    group by a.exp_type,a.dt,a.platform,groups.exp_group_id,3ord_for_ord_type,platform_type,crowd_type
) a
join
(
	select exp_type,exp_id,exp_group_id,dt
	from vipst_mobile.ads_exp_dim_day 
	where dt between get_dt_date('${dt}',-89) and '${dt}' 
	group by exp_type,exp_id,exp_group_id,dt
) d on a.exp_type = d.exp_type and a.exp_group_id = d.exp_group_id and a.dt = d.dt
left join (
    select a.exp_type,a.dt,a.platform,groups.exp_group_id
        ,sum(a.uv) as uv
        ,sum(a.user_cnt) as user_cnt
        ,sum(a.user_cnt_hmj) as user_cnt_hmj
    from (
        select a.exp_type,a.group_id_list,b.*
        from temp.dws_exp_ug_log_detail_${dt} a
        join (
            select
                dt
                ,cookie_id
                ,platform
                ,count(distinct case when crowd_type_uid='newuser' then user_id when crowd_type_uid='30d_newuser' then user_id end) as user_cnt        ----纯新客数
                ,count(distinct case when crowd_type_uid_hmj='newuser' then user_id else null end) as user_cnt_hmj                                     ----纯新客数（含马甲） 
                ,count(distinct cookie_id) as uv
                from vipst_temp_mobile.dws_newuser_cookie_d
            where dt between get_dt_date('${dt}',-89) and '${dt}'
            and platform in ('app','weixin')
            and crowd_type='newuser'
            and (abc_type like '%A%' or abc_type like '%B%')
            group by dt,cookie_id,platform
        ) b on a.platform = b.platform and a.mid = b.cookie_id and a.dt = b.dt
    ) a
    lateral view explode(split(a.group_id_list,',')) groups as exp_group_id
    group by a.exp_type,a.dt,a.platform,groups.exp_group_id
    union all
    select a.exp_type,a.dt,'all' as platform,groups.exp_group_id
        ,sum(a.uv) as uv
        ,sum(a.user_cnt) as user_cnt
        ,sum(a.user_cnt_hmj) as user_cnt_hmj
    from (
        select a.exp_type,a.group_id_list,b.*
        from temp.dws_exp_ug_log_detail_${dt} a
        join (
            select
                dt
                ,cookie_id
                ,count(distinct case when crowd_type_uid='newuser' then user_id when crowd_type_uid='30d_newuser' then user_id end) as user_cnt        ----纯新客数
                ,count(distinct case when crowd_type_uid_hmj='newuser' then user_id else null end) as user_cnt_hmj                                     ----纯新客数（含马甲） 
                ,count(distinct cookie_id) as uv
                from vipst_temp_mobile.dws_newuser_cookie_d
            where dt between get_dt_date('${dt}',-89) and '${dt}'
            and platform in ('app','weixin')
            and crowd_type='newuser'
            and (abc_type like '%A%' or abc_type like '%B%')
            group by dt,cookie_id,platform
        ) b on a.mid = b.cookie_id and a.dt = b.dt
    ) a
    lateral view explode(split(a.group_id_list,',')) groups as exp_group_id
    group by a.exp_type,a.dt,groups.exp_group_id
) c on a.exp_type = c.exp_type and a.dt = c.dt and a.platform = c.platform and a.exp_group_id = c.exp_group_id
;